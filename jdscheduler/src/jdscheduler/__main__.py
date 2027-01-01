import os
import toga
from toga.style import Pack
from toga.constants import Direction
from toga.style.pack import COLUMN, ROW, HIDDEN, VISIBLE
from datetime import *
import time
import threading
from pathlib import Path
import ctypes
import asyncio
import tempfile

if toga.platform.current_platform == "win32":
    os.environ["TOGA_WINFORMS_USE_NETFX"] = "1" #make .net framework toga complaint go away
    os.environ["TOGA_BACKEND"] = "toga_winforms"
elif toga.platform.current_platform == "iOS":
    os.environ["TOGA_BACKEND"] = "toga_iOS"
    

base_dir = Path(__file__).resolve().parent

a_day_schedule = [1, 2, 3, 5, 6, 7]
b_day_schedule = [4, 1, 2, 8, 5, 6]
c_day_schedule = [3, 4, 1, 7, 8, 5]
d_day_schedule = [2, 3, 4, 6, 7, 8]

properties = [0]
schedule_properties = [[0,1,1,1,1,1,0],[0,1,1,1,1,1,0],[0,1,1,1,1,1,0],[0,1,1,1,1,1,0],[0,1,1,1,1,1,0],[0,1,1,1,1,1,0],[0,1,1,1,1,1,0],[0,1,1,1,1,1,0],[0,1,1,1,1,1,0],[0,1,1,1,1,1,0],[0,1,1,1,1,1,0],[0,1,1,1,1,1,0],[0,1,1,1,1,1,0],[0,1,1,1,1,1,0],[0,1,1,1,1,1,0],[0,1,1,1,1,1,0],[0,1,1,1,1,1,0],[0,1,1,1,1,1,0],[0,1,1,1,1,1,0],[0,1,1,1,1,1,0]]

selected_button = None

class ScheduleBuilder:
    def __init__(self):
        self.times = [["7:40", "8:38", "Block 1"], 
                      ["8:38", "8:43", "Announcements"], 
                      ["8:43", "8:47", "Passing Period"], 
                      ["8:47", "9:45", "Block 2"], 
                      ["9:45", "9:49", "Passing Period"], 
                      ["9:49", "10:47", "Block 3"], 
                      ["10:47", "10:51", "Passing Period"], 
                      ["10:47", "11:23", "L2-1 Block 4"],
                      ["10:47", "11:55", "L3 Block 4"],
                      ["10:51", "11:23", "Lunch 1"],
                      ["11:23", "11:27", "Lunch Passing Period"], 
                      ["11:27", "12:27", "L1 Block 4"], 
                      ["11:27", "11:55", "Lunch 2"],
                      ["11:55", "11:59", "Lunch Passing Period"],
                      ["11:59", "12:27", "L2-2 Block 4"],
                      ["11:59", "12:27", "Lunch 3"],
                      ["12:27", "12:31", "Passing Period"],
                      ["12:31", "13:29", "Block 5"],
                      ["13:29", "13:33", "Passing Period"],
                      ["13:33", "14:31", "Block 6"]]

        self.name = "Regular Schedule"
    def changeTimes(self, t, name):
        self.times = t
        self.name = name

    def getCurrentPeriod(self, lunch="1"):
        texttoset = ""
        now = datetime.now()
        for i in range(len(self.times)):
            if returnSecondsSince(self.times[i][0]) > 0 and returnSecondsSince(self.times[i][1]) < 0:
                if "L1" in self.times[i][2] and lunch == "1":
                    return [self.times[i], f"{timedelta(seconds=returnSecondsAt(self.times[i][1])-returnSecondsAt(now.strftime("%H:%M:%S")))}", i]
                elif "L2" in self.times[i][2] and lunch == "2":
                    return [self.times[i], f"{timedelta(seconds=returnSecondsAt(self.times[i][1])-returnSecondsAt(now.strftime("%H:%M:%S")))}", i]
                elif "L3" in self.times[i][2] and lunch == "3":
                    return [self.times[i], f"{timedelta(seconds=returnSecondsAt(self.times[i][1])-returnSecondsAt(now.strftime("%H:%M:%S")))}", i]
                elif "L1" not in self.times[i][2] and "L2" not in self.times[i][2] and "L3" not in self.times[i][2]:
                    return [self.times[i], f"{timedelta(seconds=returnSecondsAt(self.times[i][1])-returnSecondsAt(now.strftime("%H:%M:%S")))}", i]


        closest_times = []
        for i in range(len(self.times)):
            usable_times = [self.times[i][0], self.times[i][1]]
            closest_times.append(min(usable_times, key=lambda t: abs(returnSecondsAt(t)) - returnSecondsAt(now.strftime("%H:%M"))))

        return [0, min(closest_times, key=lambda t: abs(returnSecondsAt(t) - returnSecondsAt(now.strftime("%H:%M")))), f"{timedelta(seconds=returnSecondsAt(min(closest_times, key=lambda t: abs(returnSecondsAt(t) - returnSecondsAt(now.strftime("%H:%M")))))-returnSecondsAt(now.strftime("%H:%M:%S")))}"]


regular = [["7:40", "8:38", "Block 1"], 
           ["7:50", "8:10", "activity"],
           ["8:38", "8:43", "Announcements"], 
           ["8:43", "8:47", "Passing Period"], 
           ["8:47", "9:45", "Block 2"], 
           ["9:45", "9:49", "Passing Period"], 
           ["9:49", "10:47", "Block 3"], 
           ["10:47", "10:51", "Passing Period"], 
           ["10:47", "11:23", "L2-1 Block 4"],
           ["10:47", "11:55", "L3 Block 4"],
           ["10:51", "11:23", "Lunch 1"],
           ["11:23", "11:27", "Lunch Passing Period"], 
           ["11:27", "12:27", "L1 Block 4"], 
           ["11:27", "11:55", "Lunch 2"], 
           ["11:55", "11:59", "Lunch Passing Period"],
           ["11:59", "12:27", "L2-2 Block 4"],
           ["11:59", "12:27", "Lunch 3"],
           ["12:27", "12:31", "Passing Period"],
           ["12:31", "13:29", "Block 5"],
           ["13:29", "13:33", "Passing Period"],
           ["13:33", "14:31", "Block 6"]]

lateopening = [["9:40", "10:14", "Block 1"], 
               ["10:14", "10:18", "Passing Period"], 
               ["10:18", "10:52", "Block 2"], 
               ["10:52", "10:56", "Passing Period"], 
               ["10:56", "11:31", "Block 3"], 
               ["11:31", "11:35", "Passing Period"], 
               ["11:35", "12:05", "L2-1 Block 4"],
               ["11:35", "12:39", "L3 Block 4"],
               ["11:35", "12:05", "Lunch 1"],
               ["12:05", "12:09", "Lunch Passing Period"], 
               ["12:09", "13:13", "L1 Block 4"], 
               ["12:09", "12:39", "Lunch 2"], 
               ["12:39", "12:43", "Lunch Passing Period"],
               ["12:43", "13:13", "L2-2 Block 4"],
               ["12:43", "13:13", "Lunch 3"],
               ["13:13", "13:17", "Passing Period"],
               ["13:17", "13:52", "Block 5"],
               ["13:52", "13:56", "Passing Period"],
               ["13:56", "14:31", "Block 6"]]

#inaccurate
earlydismissal = [["7:40", "8:21", "Block 1"], 
                  ["8:21", "8:26", "Announcements"], 
                  ["8:26", "8:30", "Passing Period"], 
                  ["8:30", "9:12", "Block 2"], 
                  ["9:12", "9:16", "Passing Period"], 
                  ["9:16", "9:58", "Block 3"], 
                  ["9:58", "10:02", "Passing Period"], 
                  ["10:02", "10:44", "Block 4"], 
                  ["10:44", "10:48", "Passing Period"],
                  ["10:48", "11:30", "Block 5"],
                  ["11:30", "11:34", "Passing Period"],
                  ["11:34", "12:16", "Block 6"]]

now = datetime.now()
readable = now.strftime("%I:%M:%S %p")
readable_current_date = now.strftime("%m/%d/%Y")
midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
elapsed = now - midnight
seconds_elapsed = elapsed.total_seconds()

currentschedule = ScheduleBuilder()

with open(base_dir / 'daystoignore.jdschedulerdata', 'r') as file:
    daysoff = file.readlines()

    for i in range(len(daysoff)):
        daysoff[i] = daysoff[i].strip("\n")

def parseSchedule(path):
    """
    |* jdscheduler
    ID: {name}
    T: 1431-1500/Weight Room
    T: 1530-1630/After School Activities
    """
    global schedule_properties

    schedule_properties = [[]]

    with open(path, 'r') as file:
        scheduletoset = []
        lines = file.readlines()
        if lines[0] != "|* jdscheduler\n":
            return [[], ""]
        i = 0
        schedulename = ""

        for item in lines:
            item = item.strip("\n")
            
            if item.startswith("T: "):
                scheduletoset.append([])
                t1 = item.strip("T: ").split("-")[0].strip("\n")
                t2 = item.strip("T: ").split("-")[1].split("/")[0].strip("\n")
                name = item.split("/")[1].strip("\n")
                scheduletoset[i].append(t1)
                scheduletoset[i].append(t2)
                scheduletoset[i].append(name)

                i += 1
            elif item.startswith("ID: "):
                schedulename = item.strip("ID: ").strip("\n")

            elif item.startswith("P: "):
                propertiesstring = item.split(" ")[1]

                i = 1
                j = 0
                for item in propertiesstring:
                    if i < 7:
                        schedule_properties[j].append(int(item))
                        i += 1
                    else:
                        schedule_properties[j].append(int(item))
                        i = 1
                        j += 1
                        schedule_properties.append([])
        
        try:    
            schedule_properties.remove([])
            schedule_properties.remove([])
            schedule_properties.remove([])
            schedule_properties.remove([])
        except:
            pass

        return [scheduletoset, schedulename]

def daysUntil(s):
    i = 0
    currentday = datetime.now().strftime("%m/%d/%Y")

    while datetime.strptime(currentday, "%m/%d/%Y") < datetime.strptime(s, "%m/%d/%Y"):
        currentday = addDay(currentday, 1)
        i += 1

    return i

def addDay(s, c):
    return (datetime.strptime(s, "%m/%d/%Y") + timedelta(days=1)).strftime("%m/%d/%Y")

def findNextDayOff(dy, dyo):
    i = 1

    while dy not in dyo:
        dy = addDay(dy, i)
        i += 1

    return dy

def findNextDayNotOff(dy, dyo):
    initial = dy.strip()

    dy = addDay(dy, i)
    while dy in dyo:
        dy = addDay(dy, 1)

    return dy

def returnSecondsAt(ctime):
    hour = int(ctime.split(":")[0])
    minute = int(ctime.split(":")[1])
    try:
        second = int(ctime.split(":")[2])
    except:
        second = 0

    return ((hour*60)*60) + (minute*60) + second

def returnSecondsSince(ctime):
    now = datetime.now()
    readable = now.strftime("%H:%M:%S")
    seconds = returnSecondsAt(readable)
    seconds2 = returnSecondsAt(ctime)
    return seconds-seconds2

def iterateDays(start, startingdayletter, targetdate, dyo):
    now = datetime.now()
    readable_current_date = now.strftime("%m/%d/%Y")

    while datetime.strptime(start, "%m/%d/%Y") < datetime.strptime(targetdate, "%m/%d/%Y"):
        if start not in dyo:
            if startingdayletter == "A":
                startingdayletter = "B"
            elif startingdayletter == "B":
                startingdayletter = "C"
            elif startingdayletter == "C":
                startingdayletter = "D"
            elif startingdayletter == "D":
                startingdayletter = "A"

        start = addDay(start, 1)

    return [start, startingdayletter]

with open(base_dir / 'daydate.jdschedulerdata', 'r') as file:
    day = file.readlines()
    for i in range(len(day)):
        day[i] = day[i].strip()

daylettertoset = day[0]
day_over = False
notifications_enabled = False
notification_sent = False

def check_day_over():
    global day_over
    global readable_current_date
    global day

    #print(day[1], daylettertoset, findNextDayNotOff(readable_current_date, daysoff), iterateDays(day[1], daylettertoset, findNextDayNotOff(readable_current_date, daysoff), daysoff))

    with open(base_dir / 'daydate.jdschedulerdata', 'r') as file:
        day = file.readlines()
        for i in range(len(day)):
            day[i] = day[i].strip()

    if (((seconds_elapsed > returnSecondsAt(currentschedule.times[-1][1])) and readable_current_date not in daysoff) or datetime.strptime(day[1], "%m/%d/%Y") < datetime.strptime(readable_current_date, "%m/%d/%Y")) and day_over == False:
        day_over = True

        if day[1] != iterateDays(readable_current_date, daylettertoset, findNextDayNotOff(readable_current_date, daysoff), daysoff)[0]:
            updated_schedule = iterateDays(readable_current_date, daylettertoset, findNextDayNotOff(readable_current_date, daysoff), daysoff)

            with open(base_dir / 'daydate.jdschedulerdata', 'w') as f:
                f.write(f"{updated_schedule[1]}\n")
                f.write(updated_schedule[0])
        else:
            pass
    elif seconds_elapsed < returnSecondsAt(currentschedule.times[0][0]) and readable_current_date not in daysoff and datetime.strptime(day[1], "%m/%d/%Y") == datetime.strptime(readable_current_date, "%m/%d/%Y") and day_over == False:
        day_over = True

    elif (((seconds_elapsed < returnSecondsAt(currentschedule.times[-1][1]) and seconds_elapsed > returnSecondsAt(currentschedule.times[0][0])) and readable_current_date not in daysoff) or datetime.strptime(day[1], "%m/%d/%Y") < datetime.strptime(readable_current_date, "%m/%d/%Y")) and day_over == True:
        day_over = False

    #print(f"{datetime.strptime(day[1], "%m/%d/%Y") > datetime.strptime(readable_current_date, "%m/%d/%Y")} | {readable_current_date} | {seconds_elapsed < returnSecondsAt(currentschedule.times[0][0])} | {readable_current_date not in daysoff} | {seconds_elapsed > returnSecondsAt(currentschedule.times[-1][1])} | {datetime.strptime(day[1], "%m/%d/%Y") < datetime.strptime(readable_current_date, "%m/%d/%Y")} | {seconds_elapsed} | {returnSecondsAt(currentschedule.times[0][0])} | {day_over}")

check_day_over()

if readable_current_date in daysoff:
    day_over = True

with open(base_dir / 'daydate.jdschedulerdata', 'r') as file:
    day = file.readlines()
    for i in range(len(day)):
        day[i] = day[i].strip()

with open(base_dir / 'schedule.jdschedulerdata', 'r') as file:
    schedule = file.readlines()

    for i in range(len(schedule)):
        schedule[i] = schedule[i].strip()

"""
current_date = now.strftime("%m/%d/%Y/%Y")
if readable_current_date == day[1].strip("\n"):
    print(f"Time until first bell (7:40am) : {timedelta(seconds=int((returnSecondsAt(7, 40, 0) - seconds_elapsed)))}")
else:
    print(f"Time until first bell (7:40am) : {timedelta(seconds=int(((returnSecondsAt(24, 0, 0)*daysUntil(day[1])) - seconds_elapsed)+returnSecondsAt(7, 40, 0)))}")
"""

def updatelbl(lbl, text):
    try:
        lbl.text = text
        lbl.refresh()
        lbl.window.content.refresh()
    except:
        pass

if toga.platform.current_platform == "iOS":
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
    NSURL = ObjCClass("NSURL")

    UIDocumentPickerViewController = ObjCClass("UIDocumentPickerViewController")
    UTType = ObjCClass("UTType")
    UIDocumentPickerDelegate = ObjCProtocol("UIDocumentPickerDelegate")

    plain_text = ObjCInstance(ctypes.c_void_p.in_dll(uti_lib, "UTTypePlainText"))
    csv_type = ObjCInstance(ctypes.c_void_p.in_dll(uti_lib, "UTTypeCommaSeparatedText"))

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

    async def openFile(window: toga.Window, content_types=None) -> list[Path]:
        if content_types is None:
            content_types = [UTType.item]

        # 1. Initialize the picker (asCopy=True imports a local copy into your app's sandbox)
        picker = UIDocumentPickerViewController.alloc().initForOpeningContentTypes(
            content_types, asCopy=True
        )

        # 2. Set up the delegate and attach an asyncio Future
        delegate = DocumentPickerDelegate.alloc().init()
        delegate.future = asyncio.get_running_loop().create_future()
        picker.delegate = delegate

        # Keep a strong Python reference to the delegate so garbage collection doesn't
        # destroy it before the user finishes picking a file
        window._active_picker_delegate = delegate

        try:
            # 3. Get the underlying UIViewController from Toga's window implementation and present
            view_controller = window._impl.native.rootViewController
            view_controller.presentViewController(picker, animated=True, completion=None)

            # 4. Wait until the user picks a file or cancels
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

    def sendNotification(title: str, body: str, delay_seconds: float = 5.0):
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

        delegate = DocumentPickerDelegate.alloc().init()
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

def update_time_button(window, tlabel, fblabel):
    global notification_sent
    global day_over
    global seconds_elapsed
    while True:
        now = datetime.now()
        readable = now.strftime("%I:%M:%S %p")
        readable_current_date = now.strftime("%m/%d/%Y")
        midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
        elapsed = now - midnight
        seconds_elapsed = elapsed.total_seconds()
        update_text = ""
        #f"Time until first bell (7:40am) : {timedelta(seconds=int(((returnSecondsAt(24, 0, 0)*daysUntil(day[1])) - seconds_elapsed)+returnSecondsAt(7, 40, 0)))}"
        window.loop.call_soon_threadsafe(setattr, tlabel, "text", f"Time: {readable}")

        if day_over:
            update_text = "Scheduling Error (No Days Selected)"
            update_text = f"Time until day starts ({datetime.strptime(currentschedule.times[0][0], "%H:%M").strftime("%I:%M %p")}): {timedelta(seconds=int(((returnSecondsAt("24:00")*daysUntil(day[1])) - seconds_elapsed)+returnSecondsAt(currentschedule.times[0][0])))}"
        else:
            if day[0] == "A":
                texttoupdate = currentschedule.getCurrentPeriod(lunch=schedule[8])
            elif day[0] == "B":
                texttoupdate = currentschedule.getCurrentPeriod(lunch=schedule[9])
            elif day[0] == "C":
                texttoupdate = currentschedule.getCurrentPeriod(lunch=schedule[10])
            elif day[0] == "D":
                texttoupdate = currentschedule.getCurrentPeriod(lunch=schedule[11])

            if texttoupdate[0] != 0:
                if toga.platform.current_platform == "iOS" and datetime.strptime("00:05:00", "%H:%M:%S") > datetime.strptime(texttoupdate[1], "%H:%M:%S") and notification_sent == False and "Passing Period" not in texttoupdate[0][2]:
                    sendNotification(title="Next Class Starting Soon", body="", delay_seconds=0.1)
                    notification_sent = True

                try:
                    if "Passing Period" not in texttoupdate[0][2]:
                        notification_sent = False
                except:
                    pass

                periodindex = texttoupdate[2]
                print(texttoupdate)
                print(schedule_properties[periodindex])

                if datetime.now().strftime('%A') == "Sunday" and schedule_properties[periodindex][0] == 1:
                    update_text = f"{texttoupdate[0][2].replace('L1 ', '').replace('L2 ', '').replace('L3 ', '')}: {texttoupdate[1]} Remaining"
                elif datetime.now().strftime('%A') == "Monday" and schedule_properties[periodindex][1] == 1:
                    update_text = f"{texttoupdate[0][2].replace('L1 ', '').replace('L2 ', '').replace('L3 ', '')}: {texttoupdate[1]} Remaining"
                elif datetime.now().strftime('%A') == "Tuesday" and schedule_properties[periodindex][2] == 1:
                    update_text = f"{texttoupdate[0][2].replace('L1 ', '').replace('L2 ', '').replace('L3 ', '')}: {texttoupdate[1]} Remaining"
                elif datetime.now().strftime('%A') == "Wednesday" and schedule_properties[periodindex][3] == 1:
                    update_text = f"{texttoupdate[0][2].replace('L1 ', '').replace('L2 ', '').replace('L3 ', '')}: {texttoupdate[1]} Remaining"
                elif datetime.now().strftime('%A') == "Thursday" and schedule_properties[periodindex][4] == 1:
                    update_text = f"{texttoupdate[0][2].replace('L1 ', '').replace('L2 ', '').replace('L3 ', '')}: {texttoupdate[1]} Remaining"
                elif datetime.now().strftime('%A') == "Friday" and schedule_properties[periodindex][5] == 1:
                    update_text = f"{texttoupdate[0][2].replace('L1 ', '').replace('L2 ', '').replace('L3 ', '')}: {texttoupdate[1]} Remaining"
                elif datetime.now().strftime('%A') == "Saturday" and schedule_properties[periodindex][6] == 1:
                    update_text = f"{texttoupdate[0][2].replace('L1 ', '').replace('L2 ', '').replace('L3 ', '')}: {texttoupdate[1]} Remaining"
                else:
                    update_text = "Scheduling Error (No Days Selected)"
            else:
                update_text = f"Time to next period: {texttoupdate[2]}"

        #print(update_text)
        check_day_over()
        window.loop.call_soon_threadsafe(updatelbl, fblabel, update_text)
        time.sleep(1)

class HelloWorld(toga.App):
    def startup(self):
        if toga.platform.current_platform == "iOS":
            requestNotificationPermissions()

        self.scheduletext = ""
        if day_over and date.strptime(readable_current_date, "%m/%d/%Y") != date.strptime(day[1], "%m/%d/%Y"):
            self.daylabel = toga.Label(f"Next day: {day[0]}", style=Pack(font_size=18, text_align="left"))
        else:
            self.daylabel = toga.Label(f"Today: {day[0]}", style=Pack(font_size=18, text_align="left"))

        if day[0] == "A":
            self.time = toga.Label(f"Block 1: {schedule[a_day_schedule[0]-1]}", style=Pack(font_size=14, text_align="left"))
            self.block2label = toga.Label(f"Block 2: {schedule[a_day_schedule[1]-1]}", style=Pack(font_size=14, text_align="left"))
            self.block3label = toga.Label(f"Block 3: {schedule[a_day_schedule[2]-1]}", style=Pack(font_size=14, text_align="left"))
            if schedule[8] == "1":
                self.lunch1label = toga.Label(f"Lunch 1", style=Pack(font_size=14, text_align="left"))
                self.lunch2label = toga.Label(f"Block 4 (Lunch 2): {schedule[a_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
                self.lunch3label = toga.Label(f"Block 4 (Lunch 3): {schedule[a_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
            elif schedule[8] == "2":
                self.lunch1label = toga.Label(f"Block 4 (Lunch 1): {schedule[a_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
                self.lunch2label = toga.Label(f"Lunch 2: {schedule[a_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
                self.lunch3label = toga.Label(f"Block 4 (Lunch 3): {schedule[a_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
            elif schedule[8] == "3":
                self.lunch1label = toga.Label(f"Block 4 (Lunch 1): {schedule[a_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
                self.lunch2label = toga.Label(f"Block 4 (Lunch 2): {schedule[a_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
                self.lunch3label = toga.Label(f"Lunch 3", style=Pack(font_size=14, text_align="left"))
            self.block5label = toga.Label(f"Block 5: {schedule[a_day_schedule[4]-1]}", style=Pack(font_size=14, text_align="left"))
            self.block6label = toga.Label(f"Block 6: {schedule[a_day_schedule[5]-1]}", style=Pack(font_size=14, text_align="left"))
        elif day[0] == "B":
            self.block1label = toga.Label(f"Block 1: {schedule[b_day_schedule[0]-1]}", style=Pack(font_size=14, text_align="left"))
            self.block2label = toga.Label(f"Block 2: {schedule[b_day_schedule[1]-1]}", style=Pack(font_size=14, text_align="left"))
            self.block3label = toga.Label(f"Block 3: {schedule[b_day_schedule[2]-1]}", style=Pack(font_size=14, text_align="left"))
            if schedule[9] == "1":
                self.lunch1label = toga.Label(f"Lunch 1", style=Pack(font_size=14, text_align="left"))
                self.lunch2label = toga.Label(f"Block 4 (Lunch 2): {schedule[b_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
                self.lunch3label = toga.Label(f"Block 4 (Lunch 3): {schedule[b_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
            elif schedule[9] == "2":
                self.lunch1label = toga.Label(f"Block 4 (Lunch 1): {schedule[b_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
                self.lunch2label = toga.Label(f"Lunch 2: {schedule[b_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
                self.lunch3label = toga.Label(f"Block 4 (Lunch 3): {schedule[b_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
            elif schedule[9] == "3":
                self.lunch1label = toga.Label(f"Block 4 (Lunch 1): {schedule[b_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
                self.lunch2label = toga.Label(f"Block 4 (Lunch 2): {schedule[b_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
                self.lunch3label = toga.Label(f"Lunch 3", style=Pack(font_size=14, text_align="left"))
            self.block5label = toga.Label(f"Block 5: {schedule[b_day_schedule[4]-1]}", style=Pack(font_size=14, text_align="left"))
            self.block6label = toga.Label(f"Block 6: {schedule[b_day_schedule[5]-1]}", style=Pack(font_size=14, text_align="left"))
        elif day[0] == "C":
            self.block1label = toga.Label(f"Block 1: {schedule[c_day_schedule[0]-1]}", style=Pack(font_size=14, text_align="left"))
            self.block2label = toga.Label(f"Block 2: {schedule[c_day_schedule[1]-1]}", style=Pack(font_size=14, text_align="left"))
            self.block3label = toga.Label(f"Block 3: {schedule[c_day_schedule[2]-1]}", style=Pack(font_size=14, text_align="left"))
            if schedule[10] == "1":
                self.lunch1label = toga.Label(f"Lunch 1", style=Pack(font_size=14, text_align="left"))
                self.lunch2label = toga.Label(f"Block 4 (Lunch 2): {schedule[c_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
                self.lunch3label = toga.Label(f"Block 4 (Lunch 3): {schedule[c_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
            elif schedule[10] == "2":
                self.lunch1label = toga.Label(f"Block 4 (Lunch 1): {schedule[c_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
                self.lunch2label = toga.Label(f"Lunch 2: {schedule[c_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
                self.lunch3label = toga.Label(f"Block 4 (Lunch 3): {schedule[c_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
            elif schedule[10] == "3":
                self.lunch1label = toga.Label(f"Block 4 (Lunch 1): {schedule[c_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
                self.lunch2label = toga.Label(f"Block 4 (Lunch 2): {schedule[c_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
                self.lunch3label = toga.Label(f"Lunch 3", style=Pack(font_size=14, text_align="left"))
            self.block5label = toga.Label(f"Block 5: {schedule[c_day_schedule[4]-1]}", style=Pack(font_size=14, text_align="left"))
            self.block6label = toga.Label(f"Block 6: {schedule[c_day_schedule[5]-1]}", style=Pack(font_size=14, text_align="left"))
        elif day[0] == "D":
            self.block1label = toga.Label(f"Block 1: {schedule[d_day_schedule[0]-1]}", style=Pack(font_size=14, text_align="left"))
            self.block2label = toga.Label(f"Block 2: {schedule[d_day_schedule[1]-1]}", style=Pack(font_size=14, text_align="left"))
            self.block3label = toga.Label(f"Block 3: {schedule[d_day_schedule[2]-1]}", style=Pack(font_size=14, text_align="left"))
            if schedule[11] == "1":
                self.lunch1label = toga.Label(f"Lunch 1", style=Pack(font_size=14, text_align="left"))
                self.lunch2label = toga.Label(f"Block 4 (Lunch 2): {schedule[d_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
                self.lunch3label = toga.Label(f"Block 4 (Lunch 3): {schedule[d_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
            elif schedule[11] == "2":
                self.lunch1label = toga.Label(f"Block 4 (Lunch 1): {schedule[d_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
                self.lunch2label = toga.Label(f"Lunch 2: {schedule[d_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
                self.lunch3label = toga.Label(f"Block 4 (Lunch 3): {schedule[d_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
            elif schedule[11] == "3":
                self.lunch1label = toga.Label(f"Block 4 (Lunch 1): {schedule[d_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
                self.lunch2label = toga.Label(f"Block 4 (Lunch 2): {schedule[d_day_schedule[3]-1]}", style=Pack(font_size=14, text_align="left"))
                self.lunch3label = toga.Label(f"Lunch 3", style=Pack(font_size=14, text_align="left"))
            self.block5label = toga.Label(f"Block 5: {schedule[d_day_schedule[4]-1]}", style=Pack(font_size=14, text_align="left"))
            self.block6label = toga.Label(f"Block 6: {schedule[d_day_schedule[5]-1]}", style=Pack(font_size=14, text_align="left"))
        self.timelabel = toga.Label(f"Time: {datetime.now().strftime("%I:%M:%S %p")}", style=Pack(font_size=18, text_align="left"))
        self.timeuntil = toga.Label(f"", style=Pack(font_size=18, text_align="left"))
        self.button = toga.Button(f"Settings", on_press=self.show_menu, width=160, height=40, style=Pack(margin=20))
        self.padlabel = toga.Label("", style=Pack(font_size=14, text_align="left"))
        if day_over:
            self.tomorrowsagenda = toga.Label("Tomorrow's Agenda:", style=Pack(font_size=16, text_align="left"))
        else:
            self.tomorrowsagenda = toga.Label("Today's Agenda:", style=Pack(font_size=16, text_align="left"))
        self.notificationswitch = toga.Switch("Enable notifications (iPad Only)",  value=False,  on_change=self.on_basic_toggle)
        self.column_1_box = toga.Box(children=[self.timelabel, self.daylabel, self.timeuntil, self.padlabel, self.tomorrowsagenda, self.block1label, self.block2label, self.block3label, self.lunch1label, self.lunch2label, self.lunch3label, self.block5label, self.block6label, self.button],  style=Pack(direction="column", margin=0))

        self.main_box = toga.Box(
            children=[
                self.column_1_box
            ],
            style=Pack(direction=ROW, margin=10)
        )

        self.main_window = toga.MainWindow(title=self.formal_name, size=(970, 674))
        self.main_window.content = self.main_box
        self.main_window.show()

        self.period1label = toga.Label(f"Period 1: {schedule[0]}", style=Pack(font_size=12, text_align="left"))
        self.period2label = toga.Label(f"Period 2: {schedule[1]}", style=Pack(font_size=12, text_align="left"))
        self.period3label = toga.Label(f"Period 3: {schedule[2]}", style=Pack(font_size=12, text_align="left"))
        self.period4label = toga.Label(f"Period 4: {schedule[3]}", style=Pack(font_size=12, text_align="left"))
        self.period5label = toga.Label(f"Period 5: {schedule[4]}", style=Pack(font_size=12, text_align="left"))
        self.period6label = toga.Label(f"Period 6: {schedule[5]}", style=Pack(font_size=12, text_align="left"))
        self.period7label = toga.Label(f"Period 7: {schedule[6]}", style=Pack(font_size=12, text_align="left"))
        self.period8label = toga.Label(f"Period 8: {schedule[7]}", style=Pack(font_size=12, text_align="left"))
        self.lunchadaylabel = toga.Label(f"A Day Lunch: {schedule[8]}", style=Pack(font_size=12, text_align="left"))
        self.lunchbdaylabel = toga.Label(f"B Day Lunch: {schedule[9]}", style=Pack(font_size=12, text_align="left"))
        self.lunchcdaylabel = toga.Label(f"C Day Lunch: {schedule[10]}", style=Pack(font_size=12, text_align="left"))
        self.lunchddaylabel = toga.Label(f"D Day Lunch: {schedule[11]}", style=Pack(font_size=12, text_align="left"))

        
        self.menu_column_1 = toga.Box(children=[self.period1label, 
                                                self.period2label, 
                                                self.period3label, 
                                                self.period4label, 
                                                self.period5label, 
                                                self.period6label, 
                                                self.period7label, 
                                                self.period8label, 
                                                self.lunchadaylabel, 
                                                self.lunchbdaylabel, 
                                                self.lunchcdaylabel, 
                                                self.lunchddaylabel],  
                                                style=Pack(direction="column", margin=0))

        self.period1button = toga.Button(f"Modify Period 1", style=Pack(margin=2), width=120, on_press=self.open_set_schedule)
        self.period2button = toga.Button(f"Modify Period 2", style=Pack(margin=2), width=120, on_press=self.open_set_schedule)
        self.period3button = toga.Button(f"Modify Period 3", style=Pack(margin=2), width=120, on_press=self.open_set_schedule)
        self.period4button = toga.Button(f"Modify Period 4", style=Pack(margin=2), width=120, on_press=self.open_set_schedule)
        self.period5button = toga.Button(f"Modify Period 5", style=Pack(margin=2), width=120, on_press=self.open_set_schedule)
        self.period6button = toga.Button(f"Modify Period 6", style=Pack(margin=2), width=120, on_press=self.open_set_schedule)
        self.period7button = toga.Button(f"Modify Period 7", style=Pack(margin=2), width=120, on_press=self.open_set_schedule)
        self.period8button = toga.Button(f"Modify Period 8", style=Pack(margin=2), width=120, on_press=self.open_set_schedule)
        self.lunchadaybutton = toga.Button(f"Modify A Day Lunch", style=Pack(margin=2), width=120, on_press=self.open_set_schedule)
        self.lunchbdaybutton = toga.Button(f"Modify B Day Lunch", style=Pack(margin=2), width=120, on_press=self.open_set_schedule)
        self.lunchcdaybutton = toga.Button(f"Modify C Day Lunch", style=Pack(margin=2), width=120, on_press=self.open_set_schedule)
        self.lunchddaybutton = toga.Button(f"Modify D Day Lunch", style=Pack(margin=2), width=120, on_press=self.open_set_schedule)
        self.testbutton = toga.Button(f"Test notification", style=Pack(margin=2), width=120, on_press=self.test_notification)
        self.backbutton = toga.Button("Back", on_press=self.go_back, width=120, style=Pack(margin=2))

        self.menu_column_2 = toga.Box(children=[self.period1button, 
                                                self.period2button, 
                                                self.period3button, 
                                                self.period4button, 
                                                self.period5button, 
                                                self.period6button, 
                                                self.period7button, 
                                                self.period8button, 
                                                self.lunchadaybutton, 
                                                self.lunchbdaybutton, 
                                                self.lunchcdaybutton, 
                                                self.lunchddaybutton, 
                                                self.notificationswitch, 
                                                self.testbutton, 
                                                self.backbutton], 
                                                style=Pack(direction="column", margin=0))

        self.setschedulelabel = toga.Label(f"Set Schedule Time (Currently Selected: {currentschedule.name})", style=Pack(font_size=12, text_align="left", margin=2))
        self.set_regular_schedule_button = toga.Button("Regular", on_press=self.change_schedule_regular, width=160, style=Pack(margin=2))
        self.set_late_arrival_schedule_button = toga.Button("Late Arrival", on_press=self.change_schedule_late_arrival, width=160, style=Pack(margin=2))
        self.open_custom_button = toga.Button("Open Custom", on_press=self.open_custom_schedule, width=160, style=Pack(margin=2))
        self.create_schedule_button = toga.Button("Create", on_press=self.open_create_schedule_menu, width=160, style=Pack(margin=2))

        self.menu_column_3 = toga.Box(children=[self.setschedulelabel,
                                                self.set_regular_schedule_button,
                                                self.set_late_arrival_schedule_button, 
                                                self.open_custom_button,
                                                self.create_schedule_button], 
                                                style=Pack(direction="column", margin=0))

        self.changetext = toga.TextInput(placeholder="Enter what you want to change it to...", width=360, style=Pack(direction="column", margin=2))
        self.submitbutton = toga.Button("Submit", on_press=self.submit_textbox, width=120, style=Pack(margin=2))
        self.backbutton2 = toga.Button("Back", on_press=self.go_back_scheduleset, width=120, style=Pack(margin=2))

        self.set_schedule_box = toga.Box(children=[self.changetext, self.submitbutton, self.backbutton2], style=Pack(direction=COLUMN, margin=15, gap=10))

        self.addbutton = toga.Button("+", on_press=self.append_to_schedulebox, width=20, style=Pack())
        self.backbutton3 = toga.Button("Back", on_press=self.go_back_scheduleset, width=120, style=Pack(margin=2))

        self.firstbox = toga.Box(children=[], style=Pack(direction=COLUMN, margin=2, gap=10))

        self.create_schedule_menu = toga.Box(children=[self.firstbox, 
                                                       self.addbutton, 
                                                       toga.Box(children=[toga.Button("Submit", width=60, on_press=self.write_schedule, style=Pack(margin=2)), 
                                                                          self.backbutton3, 
                                                                          toga.TextInput(placeholder="Enter Schedule Name...", width=240, style=Pack(direction="column", margin=2))])], 
                                            style=Pack(direction=COLUMN, margin=15, gap=10))

        self.menu_box = toga.Box(
            children=[
                self.menu_column_1,
                toga.Divider(direction=Direction.VERTICAL, style=Pack(margin_left=10, margin_right=10)),
                self.menu_column_2,
                toga.Divider(direction=Direction.VERTICAL, style=Pack(margin_left=10, margin_right=10)),
                self.menu_column_3,
            ],
            style=Pack(direction=ROW, margin=15, gap=10),
        )

        self.properties_box = toga.Box(children=[toga.Label("Repeats: ", font_size=14),
                                                 toga.Switch("Sunday",  value=False, font_size=12, style=Pack(margin=2)),
                                                 toga.Switch("Monday",  value=True, font_size=12, style=Pack(margin=2)),
                                                 toga.Switch("Tuesday",  value=True, font_size=12, style=Pack(margin=2)),
                                                 toga.Switch("Wednesday",  value=True, font_size=12, style=Pack(margin=2)),
                                                 toga.Switch("Thursday",  value=True, font_size=12, style=Pack(margin=2)),
                                                 toga.Switch("Friday",  value=True, font_size=12, style=Pack(margin=2)),
                                                 toga.Switch("Saturday",  value=False, font_size=12, style=Pack(margin=2)),
                                                 toga.Box(children=[toga.Button("Submit", on_press=self.submit_properties, width=120, style=Pack(margin=2)),
                                                                    toga.Button("Back", on_press=self.open_create_schedule_menu, width=120, style=Pack(margin=2))])], 
                                                          style=Pack(direction=COLUMN, margin=2, gap=10))

        timedaemon = threading.Thread(target=update_time_button, daemon=True, args=(self, self.timelabel, self.timeuntil,))
        timedaemon.start()

    def submit_properties(self, btn):
        global selected_button
        for i in range(len(properties)):
            if i != 0:
                if properties[i][0] == selected_button:
                    properties[i][1][0] = 0 if self.properties_box.children[1].value == False else 1
                    properties[i][1][1] = 0 if self.properties_box.children[2].value == False else 1
                    properties[i][1][2] = 0 if self.properties_box.children[3].value == False else 1
                    properties[i][1][3] = 0 if self.properties_box.children[4].value == False else 1
                    properties[i][1][4] = 0 if self.properties_box.children[5].value == False else 1
                    properties[i][1][5] = 0 if self.properties_box.children[6].value == False else 1
                    properties[i][1][6] = 0 if self.properties_box.children[7].value == False else 1

    def show_menu(self, btn):
        self.main_window.content = self.menu_box

    def test_notification(self, btn):
        if toga.platform.current_platform == "iOS":
            sendNotification(title="Testing", body="testing", delay_seconds=5.0)

    def go_back(self, btn):
        self.main_window.content = self.main_box

    def go_back_scheduleset(self, btn):
        self.main_window.content = self.menu_box

    def open_create_schedule_menu(self, btn):
        self.main_window.content = self.create_schedule_menu

    def open_properties_menu(self, btn):
        global selected_button
        selected_button = btn.parent
        self.main_window.content = self.properties_box

    def change_schedule_regular(self, btn):
        currentschedule.changeTimes(regular, "Regular Schedule")
        self.update_main_schedule_text()

    def remove_block(self, btn):
        try:
            for i in range(len(properties)):
                if i != 0:
                    if btn.parent in properties[i]:
                        properties.remove(properties[i])
        except:
            pass

        self.firstbox.remove(btn.parent)
        properties[0] -= 1

    def append_to_schedulebox(self, btn):
        global properties
        self.firstbox.add(toga.Box(children=[toga.Label("Start:", width=45, style=Pack(direction="column", margin=2, font_size=10)),
                                             toga.NumberInput(width=40, min=0, max=12, step=1, value=7, style=Pack(direction="column", margin=2)),
                                             toga.NumberInput(width=60, min=0, max=59, step=1, value=40, style=Pack(direction="column", margin=2)),
                                             toga.Selection(items=["AM", "PM"], width=60),
                                             toga.Label("End:", width=35, style=Pack(direction="column", margin=2, font_size=10)),
                                             toga.NumberInput(width=40, min=0, max=12, step=1, value=8, style=Pack(direction="column", margin=2)),
                                             toga.NumberInput(width=60, min=0, max=59, step=1, value=38, style=Pack(direction="column", margin=2)),
                                             toga.Selection(items=["AM", "PM"], width=60),
                                             toga.TextInput(placeholder="Period Name", width=240, style=Pack(direction="column", margin=2)), 
                                             toga.Button("-", width=20, on_press=self.remove_block),
                                             toga.Button("*", width=20, on_press=self.open_properties_menu)], 
                                             style=Pack(direction=ROW, margin=2, gap=5)))

        properties[0] += 1
        properties.append([])
        properties[properties[0]].append(btn.parent.children[0].children[-1])
        properties[properties[0]].append([0,1,1,1,1,1,0])
        
        self.firstbox.refresh()

    def change_schedule_late_arrival(self, btn):
        currentschedule.changeTimes(lateopening, "Late Arrival")
        self.update_main_schedule_text()
    def open_set_schedule(self, btn):
        self.main_window.content = self.set_schedule_box
        if btn.text == "Modify Period 1":
            self.scheduletext = "p1"
        elif btn.text == "Modify Period 2":
            self.scheduletext = "p2"
        elif btn.text == "Modify Period 3":
            self.scheduletext = "p3"
        elif btn.text == "Modify Period 4":
            self.scheduletext = "p4"
        elif btn.text == "Modify Period 5":
            self.scheduletext = "p5"
        elif btn.text == "Modify Period 6":
            self.scheduletext = "p6"
        elif btn.text == "Modify Period 7":
            self.scheduletext = "p7"
        elif btn.text == "Modify Period 8":
            self.scheduletext = "p8"
        elif btn.text == "Modify A Day Lunch":
            self.scheduletext = "al"
        elif btn.text == "Modify B Day Lunch":
            self.scheduletext = "bl"
        elif btn.text == "Modify C Day Lunch":
            self.scheduletext = "cl"
        elif btn.text == "Modify D Day Lunch":
            self.scheduletext = "dl"

    def submit_textbox(self, btn):
        inputted_text = self.changetext.value

        if self.scheduletext == "p1":
            schedule[0] = inputted_text
            self.update_main_schedule_text()
        elif self.scheduletext == "p2":
            schedule[1] = inputted_text
            self.update_main_schedule_text()
        elif self.scheduletext == "p3":
            schedule[2] = inputted_text
            self.update_main_schedule_text()
        elif self.scheduletext == "p4":
            schedule[3] = inputted_text
            self.update_main_schedule_text()
        elif self.scheduletext == "p5":
            schedule[4] = inputted_text
            self.update_main_schedule_text()
        elif self.scheduletext == "p6":
            schedule[5] = inputted_text
            self.update_main_schedule_text()
        elif self.scheduletext == "p7":
            schedule[6] = inputted_text
            self.update_main_schedule_text()
        elif self.scheduletext == "p8":
            schedule[7] = inputted_text
            self.update_main_schedule_text()
        elif self.scheduletext == "al":
            schedule[8] = inputted_text
            self.update_main_schedule_text()
        elif self.scheduletext == "bl":
            schedule[9] = inputted_text
            self.update_main_schedule_text()
        elif self.scheduletext == "cl":
            schedule[10] = inputted_text
            self.update_main_schedule_text()
        elif self.scheduletext == "dl":
            schedule[11] = inputted_text
            self.update_main_schedule_text()

        with open(base_dir / 'schedule.jdschedulerdata', 'w') as file:
            for item in schedule:
                file.write(f"{item}\n")

        self.main_window.content = self.menu_box
    def update_main_schedule_text(self):
        if day[0] == "A":
            self.block1label.text = f"Block 1: {schedule[a_day_schedule[0]-1]}"
            self.block2label.text = f"Block 2: {schedule[a_day_schedule[1]-1]}"
            self.block3label.text = f"Block 3: {schedule[a_day_schedule[2]-1]}"
            if schedule[8] == "1":
                self.lunch1label.text = f"Lunch 1"
                self.lunch2label.text = f"Block 4 (Lunch 2): {schedule[a_day_schedule[3]-1]}"
                self.lunch3label.text = f"Block 4 (Lunch 3): {schedule[a_day_schedule[3]-1]}"
            elif schedule[8] == "2":
                self.lunch1label.text = f"Block 4 (Lunch 1): {schedule[a_day_schedule[3]-1]}"
                self.lunch2label.text = f"Lunch 2: {schedule[a_day_schedule[3]-1]}"
                self.lunch3label.text = f"Block 4 (Lunch 3): {schedule[a_day_schedule[3]-1]}"
            elif schedule[8] == "3":
                self.lunch1label.text = f"Block 4 (Lunch 1): {schedule[a_day_schedule[3]-1]}"
                self.lunch2label.text = f"Block 4 (Lunch 2): {schedule[a_day_schedule[3]-1]}"
                self.lunch3label.text = f"Lunch 3"
            self.block5label = f"Block 5: {schedule[a_day_schedule[4]-1]}"
            self.block6label = f"Block 6: {schedule[a_day_schedule[5]-1]}"
        elif day[0] == "B":
            self.block1label.text = f"Block 1: {schedule[b_day_schedule[0]-1]}"
            self.block2label.text = f"Block 2: {schedule[b_day_schedule[1]-1]}"
            self.block3label.text = f"Block 3: {schedule[b_day_schedule[2]-1]}"
            if schedule[9] == "1":
                self.lunch1label.text = f"Lunch 1"
                self.lunch2label.text = f"Block 4 (Lunch 2): {schedule[b_day_schedule[3]-1]}"
                self.lunch3label.text = f"Block 4 (Lunch 3): {schedule[b_day_schedule[3]-1]}"
            elif schedule[9] == "2":
                self.lunch1label.text = f"Block 4 (Lunch 1): {schedule[b_day_schedule[3]-1]}"
                self.lunch2label.text = f"Lunch 2: {schedule[b_day_schedule[3]-1]}"
                self.lunch3label.text = f"Block 4 (Lunch 3): {schedule[b_day_schedule[3]-1]}"
            elif schedule[9] == "3":
                self.lunch1label.text = f"Block 4 (Lunch 1): {schedule[b_day_schedule[3]-1]}"
                self.lunch2label.text = f"Block 4 (Lunch 2): {schedule[b_day_schedule[3]-1]}"
                self.lunch3label.text = f"Lunch 3"
            self.block5label.text = f"Block 5: {schedule[b_day_schedule[4]-1]}"
            self.block6label.text = f"Block 6: {schedule[b_day_schedule[5]-1]}"
        elif day[0] == "C":
            self.block1label.text = f"Block 1: {schedule[c_day_schedule[0]-1]}"
            self.block2label.text = f"Block 2: {schedule[c_day_schedule[1]-1]}"
            self.block3label.text = f"Block 3: {schedule[c_day_schedule[2]-1]}"
            if schedule[10] == "1":
                self.lunch1label.text = f"Lunch 1"
                self.lunch2label.text = f"Block 4 (Lunch 2): {schedule[c_day_schedule[3]-1]}"
                self.lunch3label.text = f"Block 4 (Lunch 3): {schedule[c_day_schedule[3]-1]}"
            elif schedule[10] == "2":
                self.lunch1label.text = f"Block 4 (Lunch 1): {schedule[c_day_schedule[3]-1]}"
                self.lunch2label.text = f"Lunch 2: {schedule[c_day_schedule[3]-1]}"
                self.lunch3label.text = f"Block 4 (Lunch 3): {schedule[c_day_schedule[3]-1]}"
            elif schedule[10] == "3":
                self.lunch1label.text = f"Block 4 (Lunch 1): {schedule[c_day_schedule[3]-1]}"
                self.lunch2label.text = f"Block 4 (Lunch 2): {schedule[c_day_schedule[3]-1]}"
                self.lunch3label.text = f"Lunch 3"
            self.block5label.text = f"Block 5: {schedule[c_day_schedule[4]-1]}"
            self.block6label.text = f"Block 6: {schedule[c_day_schedule[5]-1]}"
        elif day[0] == "D":
            self.block1label.text = f"Block 1: {schedule[d_day_schedule[0]-1]}"
            self.block2label.text = f"Block 2: {schedule[d_day_schedule[1]-1]}"
            self.block3label.text = f"Block 3: {schedule[d_day_schedule[2]-1]}"
            if schedule[11] == "1":
                self.lunch1label.text = f"Lunch 1"
                self.lunch2label.text = f"Block 4 (Lunch 2): {schedule[d_day_schedule[3]-1]}"
                self.lunch3label.text = f"Block 4 (Lunch 3): {schedule[d_day_schedule[3]-1]}"
            elif schedule[11] == "2":
                self.lunch1label.text = f"Block 4 (Lunch 1): {schedule[d_day_schedule[3]-1]}"
                self.lunch2label.text = f"Lunch 2: {schedule[d_day_schedule[3]-1]}"
                self.lunch3label.text = f"Block 4 (Lunch 3): {schedule[d_day_schedule[3]-1]}"
            elif schedule[11] == "3":
                self.lunch1label.text = f"Block 4 (Lunch 1): {schedule[d_day_schedule[3]-1]}"
                self.lunch2label.text = f"Block 4 (Lunch 2): {schedule[d_day_schedule[3]-1]}"
                self.lunch3label.text = f"Lunch 3"
            self.block5label.text = f"Block 5: {schedule[d_day_schedule[4]-1]}"
            self.block6label.text = f"Block 6: {schedule[d_day_schedule[5]-1]}"

        self.period1label.text = f"Period 1: {schedule[0]}"
        self.period2label.text = f"Period 2: {schedule[1]}"
        self.period3label.text = f"Period 3: {schedule[2]}"
        self.period4label.text = f"Period 4: {schedule[3]}"
        self.period5label.text = f"Period 5: {schedule[4]}"
        self.period6label.text = f"Period 6: {schedule[5]}"
        self.period7label.text = f"Period 7: {schedule[6]}"
        self.period8label.text = f"Period 8: {schedule[7]}"
        self.lunchadaylabel.text = f"A Day Lunch: {schedule[8]}"
        self.lunchbdaylabel.text = f"B Day Lunch: {schedule[9]}"
        self.lunchcdaylabel.text = f"C Day Lunch: {schedule[10]}"
        self.lunchddaylabel.text = f"D Day Lunch: {schedule[11]}"
        self.setschedulelabel.text = f"Set Schedule Time (Currently Selected: {currentschedule.name})"

    def on_basic_toggle(self, widget):
        global notifications_enabled
        notifications_enabled = widget.value

    async def write_schedule(self, widget):
        scheduletowrite = []
        blocks = self.firstbox.children

        if toga.platform.current_platform == 'iOS':
            writestr = ""
            writestr = writestr + "|* jdscheduler\n"
            writestr = writestr + f"ID: {self.create_schedule_menu.children[2].children[2].value}\n"
            for i in range(len(blocks)):
                if len(blocks[i].children) > 0:
                    if any(isinstance(child, toga.TextInput) for child in blocks[i].children):
                        t1 = blocks[i].children[1].value
                        t2 = blocks[i].children[2].value
                        t3 = blocks[i].children[5].value
                        t4 = blocks[i].children[6].value

                        if blocks[i].children[1].value == 12 and blocks[i].children[3].value == "AM":
                            t1 = 0
                        if blocks[i].children[1].value != 12 and blocks[i].children[3].value == "PM":
                            t1 += 12
                        if blocks[i].children[5].value == 12 and blocks[i].children[3].value == "AM":
                            t3 = 0
                        if blocks[i].children[5].value != 12 and blocks[i].children[3].value == "PM":
                            t3 += 12

                        writestr = writestr + f"T: {int(t1):02d}:{int(t2):02d}-{int(t3):02d}:{int(t4):02d}/{blocks[i].children[8].value}\n"

            writestr = writestr + "P: "
            if len(properties) >= 1:
                    for i in range(len(properties)):
                        if i != 0:
                            for j in range(7):
                                writestr = writestr + f"{str(properties[i][1][j])}"

            await saveFile(self.main_window, filename=f"{self.create_schedule_menu.children[2].children[2].value}.txt", content=f"{writestr}\n")

        else:
            with open(base_dir / f"{self.create_schedule_menu.children[2].children[2].value}.txt", 'w') as file: 
                file.write("|* jdscheduler\n")
                file.write(f"ID: {self.create_schedule_menu.children[2].children[2].value}\n")
                for i in range(len(blocks)):
                    if len(blocks[i].children) > 0:
                        if any(isinstance(child, toga.TextInput) for child in blocks[i].children):
                            t1 = blocks[i].children[1].value
                            t2 = blocks[i].children[2].value
                            t3 = blocks[i].children[5].value
                            t4 = blocks[i].children[6].value

                            if blocks[i].children[1].value == 12 and blocks[i].children[3].value == "AM":
                                t1 = 0
                            if blocks[i].children[1].value != 12 and blocks[i].children[3].value == "PM":
                                t1 += 12
                            if blocks[i].children[5].value == 12 and blocks[i].children[3].value == "AM":
                                t3 = 0
                            if blocks[i].children[5].value != 12 and blocks[i].children[3].value == "PM":
                                t3 += 12

                            file.write(f"T: {int(t1):02d}:{int(t2):02d}-{int(t3):02d}:{int(t4):02d}/{blocks[i].children[8].value}\n")

                writestr = ""
                if len(properties) >= 1:
                    for i in range(len(properties)):
                        if i != 0:
                            for j in range(7):
                                writestr = writestr + str(properties[i][1][j])

                file.write(f"P: {writestr}")

    async def open_custom_schedule(self, widget):
        if toga.platform.current_platform == "iOS":
            paths = await openFile(self.main_window, content_types=[plain_text, csv_type],)
            if paths:
                print(f"Opened: {paths[0]}")
                scheduletoset = parseSchedule(paths[0])

                currentschedule.changeTimes(scheduletoset[0], scheduletoset[1].split(".")[0])

                self.update_main_schedule_text()
            else:
                pass
        else:
            path = await self.main_window.dialog(toga.OpenFileDialog("Open File"))
            if path:
                scheduletoset = parseSchedule(base_dir / path.name)

                currentschedule.changeTimes(scheduletoset[0], scheduletoset[1])

                check_day_over()
                self.update_main_schedule_text()

def main():
    return HelloWorld("jdscheduler", "org.beeware.jdscheduler")

if __name__ == "__main__":
    main().main_loop()
