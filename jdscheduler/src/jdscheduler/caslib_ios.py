import ctypes
from rubicon.objc import NSObject, ObjCClass, ObjCProtocol, objc_method, Block, ObjCInstance
from rubicon.objc.runtime import load_library

load_library("/System/Library/Frameworks/UserNotifications.framework/UserNotifications")
uti_lib = load_library("UniformTypeIdentifiers")

UNUserNotificationCenter = ObjCClass("UNUserNotificationCenter")
UNMutableNotificationContent = ObjCClass("UNMutableNotificationContent")
UNTimeIntervalNotificationTrigger = ObjCClass("UNTimeIntervalNotificationTrigger")
UNNotificationRequest = ObjCClass("UNNotificationRequest")
UNNotificationSound = ObjCClass("UNNotificationSound")

UIDocumentPickerViewController = ObjCClass("UIDocumentPickerViewController")
UTType = ObjCClass("UTType")
UIDocumentPickerDelegate = ObjCProtocol("UIDocumentPickerDelegate")

plain_text = ObjCInstance(ctypes.c_void_p.in_dll(uti_lib, "UTTypePlainText"))
csv_type = ObjCInstance(ctypes.c_void_p.in_dll(uti_lib, "UTTypeCommaSeparatedText"))

# good god this is terrible
class DocumentPickerDelegate(NSObject, protocols=[UIDocumentPickerDelegate]):
    @objc_method
    def documentPicker_didPickDocumentsAtURLs_(self, controller, urls) -> None:
        selected_paths = [Path(str(url.path)) for url in urls]
        if hasattr(self, "future") and not self.future.done():
            self.future.set_result(selected_paths)

    @objc_method
    def documentPickerWasCancelled_(self, controller) -> None:
        if hasattr(self, "future") and not self.future.done():
            self.future.set_result([])

# christ almighty
async def openFile(window: toga.Window, content_types=None) -> list[Path]:
    if content_types is None:
        content_types = [UTType.item]

    # Initialize the picker (asCopy=True imports a local copy into your app's sandbox)
    picker = UIDocumentPickerViewController.alloc().initForOpeningContentTypes(
        content_types, asCopy=True
    )

    # 2. Set up the delegate and attach an asyncio Future
    delegate = DocumentPickerDelegate.alloc().init()
    delegate.future = asyncio.get_running_loop().create_future()
    picker.delegate = delegate

    # Keep a strong Python reference to the delegate so garbage collection doesn't destroy it before the user finishes picking a file
    window._active_picker_delegate = delegate

    try:
        # Get the underlying UIViewController from Toga's window implementation and present
        view_controller = window._impl.native.rootViewController
        view_controller.presentViewController(picker, animated=True, completion=None)

        # Wait until the user picks a file or cancels
        return await delegate.future
    finally:
        # Clean up the reference once complete
        window._active_picker_delegate = None

def requestNotificationPermissions():
    center = UNUserNotificationCenter.currentNotificationCenter()

    options = (1 << 0) | (1 << 1) | (1 << 2) # Options: Badge (1 << 0) | Sound (1 << 1) | Alert (1 << 2) = 7

    def completion_handler(granted: bool, error: ObjCClass):
        if granted:
            print("Notification permission granted.")
        else:
            print("Notification permission denied.")

    # Wrap the Python callback in an Objective-C Block
    block_handler = Block(completion_handler, None, ctypes.c_bool, ctypes.c_void_p)
    center.requestAuthorizationWithOptions(options, completionHandler=block_handler)

def sendNotification(title: str, body: str, delay_seconds=5.0):
    center = UNUserNotificationCenter.currentNotificationCenter()
    content = UNMutableNotificationContent.alloc().init()
    content.title = title
    content.body = body
    content.sound = UNNotificationSound.defaultSound

    trigger = UNTimeIntervalNotificationTrigger.triggerWithTimeInterval(delay_seconds, repeats=False) #declare delay
    request = UNNotificationRequest.requestWithIdentifier("toga-local-notif", content=content, trigger=trigger) #send notification request?

    def add_completion(error: ObjCClass) -> None:
        if error:
            print("Error scheduling notification:", error)

    block_handler = Block(add_completion, None, ctypes.c_void_p)
    center.addNotificationRequest(request, withCompletionHandler=block_handler)

async def saveFile(window, filename: str, content: str | bytes,) -> Path | None:
    """Write content to a temp file and open the iOS Save/Export picker."""
    loop = asyncio.get_running_loop()
    future = loop.create_future()

    # 1. Write the data to a temporary file inside the app's sandbox
    temp_dir = Path(tempfile.gettempdir())
    temp_file = temp_dir / filename
    if isinstance(content, str):
        temp_file.write_text(content, encoding="utf-8")
    else:
        temp_file.write_bytes(content)

    # 2. Convert the temp path into an Objective-C NSURL
    file_url = NSURL.fileURLWithPath_(str(temp_file))

    delegate = _DocumentExportDelegate.alloc().init()
    delegate.future = future

    # 3. Present the picker in export mode (asCopy=True copies it to the destination)
    picker = UIDocumentPickerViewController.alloc().initForExportingURLs_asCopy_(
        [file_url], True
    )
    picker.delegate = delegate

    window._native_export_delegate = delegate
    window._impl.native.rootViewController.presentViewController_animated_completion_(
        picker, True, None
    )

    try:
        return await future
    finally:
        del window._native_export_delegate
        # Clean up the temporary file in your sandbox
        if temp_file.exists():
            temp_file.unlink()
