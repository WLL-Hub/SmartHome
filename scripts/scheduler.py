import threading
import time


class Scheduler:

    def __init__(self):
        self.tasks = []
        self.running = False
        self.thread = None

    def schedule_task(self, function, interval):
        self.tasks.append({
            "function": function,
            "interval": interval,
            "last_run": 0
        })

    def run_pending(self):

        current_time = time.monotonic()

        for task in self.tasks:
            if current_time - task["last_run"] >= task["interval"]:
                task["function"]()
                task["last_run"] = current_time

    def start_scheduler(self):

        if self.running:
            return

        self.running = True

        def run():
            while self.running:
                try:
                    self.run_pending()
                except Exception as error:
                    print(f"Scheduler-Fehler: {error}")

                time.sleep(1)

        self.thread = threading.Thread(
            target=run,
            daemon=True
        )

        self.thread.start()

    def stop_scheduler(self):
        self.running = False

        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=2)