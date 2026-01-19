import boto3 
import requests 
from datetime import *
import time

client = boto3.client("ec2", region_name= "us-east-1")

# ---------------------------------------------------------
# DEPARTMENT 1: THE SCOUT (Find the Target)
# ---------------------------------------------------------
def get_target_instance():
    # Logic: Describe Instances -> Filter by Tag -> Return ID and Public IP
    # If no instance found, return None
    response= client.describe_instances(
    Filters= [
            {
            'Name':'tag:Role',
            'Values':['unstable-web-server']
            }
        ]
    )
    for reserv in response['Reservations']:
        for instance in reserv['Instances']:
            inst_id = instance['InstanceId']
            inst_state = instance['State']['Name']
            inst_ip = instance['PublicIpAddress']
            return inst_state, inst_id, inst_ip
        # app_port = 9000
    
    site_status_code = requests.get(f"http://{inst_ip}", timeout= 5).status_code

    if site_status_code == 200:
        print("The Application works perfectly")
    else:
        print(f"The website is Down. status code: {site_status_code}. Fixing it...")
        create_backup(inst_id)
        restart_and_wait(inst_id)
        check_health(inst_ip)
    return None
    pass 

# ---------------------------------------------------------
# DEPARTMENT 2: THE ARCHIVIST (Save Data)
# ---------------------------------------------------------
def create_backup(instance_id):
    # Logic: Create Snapshot -> Tag with Date -> Return Snapshot ID
    #creating snapshot
    try:
        current_time = datetime.now().strftime("%Y-%m-%d-%H-%M")
        snapshots = client.create_snapshots(
            InstanceSpecification={ 
            'InstanceId':instance_id
            },
            TagSpecifications=[
                    {
                    'ResourceType': 'snapshot',
                    'Tags': 
                        [
                            {
                            'Key': 'Type',
                            'Value': 'Automated-Crash-Backup',
                            },
                            {
                            'Key': 'Date',
                            'Value': current_time
                            }
                        ]
                    },
                ],
            )
        snap_id = snapshots['Snapshots']
        return snap_id
    except Exception as error:
        print(f"Backup Failed: {error}")
    pass

# ---------------------------------------------------------
# DEPARTMENT 3: THE ENGINEER (Fix It)
# ---------------------------------------------------------
def restart_and_wait(instance_id):
    print(f"🔧 Engineer: Stopping instance {instance_id}...")
    
    # 1. STOP the instance
    client.stop_instances(InstanceIds=[instance_id])
    
    # 2. WAIT for it to completely stop
    print("⏳ Waiting for instance to STOP...")
    waiter_stopped = client.get_waiter('instance_stopped')
    waiter_stopped.wait(InstanceIds=[instance_id])
    print("✅ Instance is STOPPED.")

    # 3. START the instance
    print(f"🔧 Engineer: Starting instance {instance_id}...")
    client.start_instances(InstanceIds=[instance_id])

    # 4. WAIT for it to be running again
    print("⏳ Waiting for instance to RUN...")
    waiter_running = client.get_waiter('instance_running')
    waiter_running.wait(InstanceIds=[instance_id])
    
    print("✅ Instance is RUNNING (OS Level).")
    
    # 5. Application Buffer
    print("⏳ Waiting 30 seconds for Application to initialize...")
    time.sleep(30)

# ---------------------------------------------------------
# DEPARTMENT 4: THE DOCTOR (The Decision Maker)
# ---------------------------------------------------------
def check_health(ip_address,inst_id):
    # Logic: requests.get(ip) -> try/except -> Return True/False
    if not ip_address:
        return False

    url = f"http://{ip_address}:9000"

    try:
        site_status_code = requests.get(url, timeout= 5).status_code
        if site_status_code == 200:
            print("The Application works perfectly")
            return True
        else:
            return False
    except requests.exceptions.ConnectionError:
        print("The server is UP. But, refuses to connect")
        return False
    except requests.exceptions.Timeout:
        print("Connection Timed out: The server is not responding")
        return False
    except Exception as e:
        print(f"Unknown error!: {e}")
        return False


def main():

    target = get_target_instance()

    if not target:
        print("Error: No server found.")
        return
    
    target_state, target_id, target_ip = target
    
    print(f"Target found: {target_id}")

    if check_health(target_ip, target_id):
        print("System is healthy.")
    else:
        print("🚨 Alert!: System is Down. Fixing...")
        
        create_backup(target_id)       # 1. Save Data
        restart_and_wait(target_id)    # 2. Reboot (Stop/Start)
        # ------------------------------------------

        print("🔄 Refreshing instance details (IP changed after restart)...")
        target = get_target_instance()
        
        # Unpack the NEW details
        target_state, target_id, target_ip = target
        print(f"🆕 New IP Address: {target_ip}")
        
        # 4. Final Check with the NEW IP
        if check_health(target_ip, target_id):
            print("🦅 System Revived!")
        else:
            print("💀 Revival Failed (Check if Docker is set to auto-start!)")


if __name__ == "__main__":
    main()