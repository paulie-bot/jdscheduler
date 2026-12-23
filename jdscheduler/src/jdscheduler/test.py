import toga
from toga.style import Pack
from toga.style.pack import COLUMN

class SwitchDemo(toga.App):
    def startup(self):
        # 1. Basic standalone switch
        self.basic_switch = toga.Switch(
            "Enable notifications",
            value=True,  # Initial state (True = on, False = off)
            on_change=self.on_basic_toggle,
        )

        # 2. Group of switches acting like radio buttons
        self.radio_switches = []
        options = ["Option A", "Option B", "Option C"]
        
        for option in options:
            sw = toga.Switch(
                option,
                on_change=self.on_radio_select,
            )
            self.radio_switches.append(sw)

        # Default the first option to True
        self.radio_switches[0].value = True

        # Add widgets to the layout
        box = toga.Box(
            children=[self.basic_switch, *self.radio_switches],
            style=Pack(direction=COLUMN, margin=20, gap=10),
        )

        self.main_window = toga.MainWindow(title=self.formal_name)
        self.main_window.content = box
        self.main_window.show()

    def on_basic_toggle(self, widget):
        print(f"Notifications enabled: {widget.value}")

    def on_radio_select(self, widget):
        # When one switch is turned ON, turn all other switches in the group OFF
        if widget.value:
            for sw in self.radio_switches:
                if sw is not widget:
                    sw.value = False
            print(f"Selected: {widget.text}")
        # Prevent unchecking the active option so one always stays selected
        elif not any(sw.value for sw in self.radio_switches):
            widget.value = True

def main():
    return SwitchDemo("Switch Demo", "org.beeware.switchdemo")

if __name__ == "__main__":
    main().main_loop()
