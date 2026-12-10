import time


class AutomationRunner:

    def __init__(self, automation_service, interval=10):
        self.automation_service = automation_service
        self.interval = interval
        self.running = False

    def check_automations(self):
        self.automation_service.run_automations()

    def start(self):
        self.running = True

        while self.running:
            try:
                self.check_automations()
                time.sleep(self.interval)

            except Exception as error:
                print(f"Automatisierungsfehler: {error}")
                time.sleep(self.interval)

    def stop(self):
        self.running = False


if __name__ == "__main__":
    print("Automation Runner wird später über main.py gestartet.")