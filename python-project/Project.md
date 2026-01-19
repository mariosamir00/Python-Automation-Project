# 🦅 The Phoenix Protocol: Self-Healing Infrastructure

## 1. Business Scenario 🏢
You are the DevOps Engineer for a startup. You have a critical legacy web server that is unstable and crashes randomly. You cannot rewrite the app yet, so you need an automated **"Watchdog"** to keep it alive.

## 2. The Mission 🎯
Build a Python automation bot that monitors the website. If the site dies, the bot must:
1.  **Save** the data (Snapshot).
2.  **Revive** the server (Restart).
3.  **Notify** the team (Alerting).

---

## 3. The Architecture 🏗️
This project requires you to stitch together every concept you have learned.

### Phase 1: The Setup (Manual Preparation)
Before writing code, create your "Laboratory":
* **Launch an EC2 Instance:** Install a simple web server (Apache/Nginx/Docker) on it.
* **Tag It:** Key: `Role`, Value: `Unstable-Web-Server`. 
    * *Constraint:* Do **not** use the Instance ID in your script; find it by Tag.
* **Break It:** Learn how to manually stop the service or the instance to test your script.

### Phase 2: The Logic (The Script) 🧠
Write a single Python script (`phoenix.py`) following this algorithm:

#### 1. The Sentry (Monitoring) 🩺
* **Action:** Use the `requests` library to ping the website URL.
* **Logic:**
    * If `Status Code == 200`: Print "✅ System Healthy" and exit.
    * If `ConnectionError` or `500`: Trigger the **Emergency Protocol**.

#### 2. The Evidence (Backup) 💾
* **Action:** Before touching the broken server, create an EBS Snapshot immediately.
* **Tagging:** Tag the snapshot with `Type: Automated-Crash-Backup` and `Date: [Today]`.
* **Goal:** Preserve state in case the restart fails.

#### 3. The Revival (Remediation) ⚡
* **Action:** Reboot the instance using `boto3`.
* **Waiter:** Pause the script until the instance state is `running` and status checks pass.

#### 4. The Alert (Notification) 📧
* **Action:** Send an email (SES/SMTP) stating: *"Server Crashed. Snapshot [ID] created. Server Restarted successfully."*

#### 5. The Janitor (Cleanup) 🧹
* **Action:** Scan snapshots. If `Crash Backups > 5`, delete the oldest to optimize costs.

---

## 4. Senior Engineer Constraints 🛡️
To make this a portfolio-worthy project, follow these rules:
1.  **No Hardcoded IDs:** Script must discover the server dynamically via tags.
2.  **Graceful Error Handling:** If a snapshot fails, log the error but still proceed with the restart.
3.  **Logging:** Implement a proper logger to save history to `watchdog.log` with timestamps.