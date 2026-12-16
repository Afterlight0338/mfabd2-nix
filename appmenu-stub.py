# Stand-in com.canonical.AppMenu.Registrar while the MFABD2 UI runs.
# Avalonia registers its window menu there; without an owner the call fails with
# "name is not activatable" and MFA shows an error popup (its own filter only matches
# dbus-daemon's wording, not dbus-broker's). Exits when the UI is gone.
import asyncio, subprocess
from dbus_next.aio import MessageBus
from dbus_next.service import ServiceInterface, method

class Registrar(ServiceInterface):
    def __init__(self): super().__init__("com.canonical.AppMenu.Registrar")
    @method()
    def RegisterWindow(self, windowId: "u", menuObjectPath: "o"): pass
    @method()
    def UnregisterWindow(self, windowId: "u"): pass
    @method()
    def GetMenuForWindow(self, windowId: "u") -> "so": return ["", "/"]

async def main():
    bus = await MessageBus().connect()
    bus.export("/com/canonical/AppMenu/Registrar", Registrar())
    await bus.request_name("com.canonical.AppMenu.Registrar")
    await asyncio.sleep(60)  # grace for the UI to start
    while subprocess.run(["pgrep", "-f", "MFAAvalonia.dll"], capture_output=True).returncode == 0:
        await asyncio.sleep(5)

asyncio.run(main())
