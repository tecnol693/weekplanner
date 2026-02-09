from dotenv import load_dotenv
import os
import json
import ast
import sys
import readchar
from pathlib import Path
from platformdirs import user_config_dir
from colorama import init, Fore, Back, Style, AnsiToWin32

init()
load_dotenv()

DEFAULT_CONFIG = {
    "SCHEDULE": [[None for _ in range(24)] for _ in range(7)],
    "START": 0,
    "END": 23,
    "H24": True,
    "ALIGNMENT": False,
}

config_dir = Path(user_config_dir("weekplanner"))
config_path = config_dir / "config.json"

if not config_path.exists():
    config_dir.mkdir(parents=True, exist_ok=True)
    config_path.write_text(
        json.dumps(DEFAULT_CONFIG, indent=2)
    )

with config_path.open("r") as file:
    config = json.load(file)

schedule = config.get("SCHEDULE", DEFAULT_CONFIG["SCHEDULE"])
start = int(config.get("START", DEFAULT_CONFIG["START"]))
end = int(config.get("END", DEFAULT_CONFIG["END"]))
h24 = bool(config.get("H24", DEFAULT_CONFIG["H24"]))
alignment = bool(config.get("ALIGNMENT", DEFAULT_CONFIG["ALIGNMENT"]))

index = 0
choiceSetting = 0
dWeek = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]
daysWeek = ["Monday", "Tuesday", "Wensday", "Thursday", "Friday", "Saturday", "Sunday"]

def set_json(key, value):
    with config_path.open("r") as file:
        config = json.load(file)
    
    config[key] = value

    with config_path.open("w") as file:
        json.dump(config, file, indent=2)


def inputTime(time):
    time = time.lower().replace(" ", "")
    am = False
    pm = False
    mnt = 0

    if time.endswith("am"):
        time = time[:-2]
        am = True
    elif time.endswith("pm"):
        time = time[:-2]
        pm = True

    if ":00" in time:
        try:
            time = int(time[:-3])
        except ValueError:
            return -1
        return time+12*pm

    try:
        time = int(time)
    except ValueError:
        return -1
    
    if(time>23 or time<0):
        return -1

    if(time>12 and (am or pm)):
        return -1

    return time+12*pm


def inputDay(day):
    try:
        if int(day) in range(1, 8):
            return int(day) - 1
    except ValueError:
        for i in range(len(daysWeek)):
            day = day.lower().replace(" ", "")
            if day in (daysWeek[i].lower(), dWeek[i].lower()):
                return i
        print()
        print(Fore.RED + "Please enter a valid day." + Style.RESET_ALL, end="")
        input()
        return -1


def clearMenu(line):
    for i in range(line):
        sys.stdout.write('\033[1A')
        sys.stdout.write('\033[2K')


def showSchedule():
    global schedule, start, end, h24, alignment

    os.system('clear')
    print("\t|\tMo\t|\tTu\t|\tWe\t|\tTh\t|\tFr\t|\tSa\t|\tSu\t|")
    print("--------+"+"---------------+"*7)

    for i in range(start, end + 1):
        if h24:
            time = f"{i}:00" + " "*(4 - (i >= 10))
        else:
            period = "AM" if i < 12 else "PM"
            hour = i if i <= 12 else i - 12
            time = f"{hour}:00" + f" {period}"
            if i<10 or 13 <= i < 22:
                time = " " + time

        if i % 2 == 1:
            print(Fore.MAGENTA, end="")
        print(f"{time}" + Style.RESET_ALL + "|", end="")
        
        if schedule[0][i] is None:
            print("\t", end="")

        for j in range(7):
            if schedule[j][i] is None:
                print("\t|", end="")
                if not (j + 1 < len(schedule) and schedule[j + 1][i] is not None):
                    print("\t", end="")
            else:
                if i % 2 == 1:
                    print(Fore.MAGENTA, end="")

                if(schedule[j][i]==schedule[j][i+1] or schedule[j][i]==schedule[j][i-1]):
                    #print(Back.LIGHTBLACK_EX + Fore.WHITE, end="")
                    print(Back.MAGENTA + Fore.BLACK, end="")
                
                if alignment:
                    print(" "*int((15 - len(schedule[j][i]))/2), end="")

                if(schedule[j][i]!=schedule[j][i-1]):
                    print(schedule[j][i], end="")
                else:
                    print(" " * len(schedule[j][i]), end="")

                if not alignment:
                    tab = " " * (15-len(str(schedule[j][i]))) + Style.RESET_ALL + ("|" if len(str(schedule[j][i])) >= 6 else "|")
                else:
                    tab = " " * int((8-len(schedule[j][i])/2)) + Style.RESET_ALL + "|"
                print(tab + ("\t" if j < len(schedule)-1 and schedule[j+1][i] is None else ""), end="")
        print()
    print()


def showMenu():
    global index
    print("Menu:")
    while True:
        print(" ● Manage Task" if index != 0 else "<●>Manage Task")
        print(" ● Settings" if index != 1 else "<●>Settings")
        print(" ● How to" if index != 2 else "<●>How to")
        print(" ● Reset" if index != 3 else "<●>Reset")
        print(" ● Exit" if index != 4 else "<●>Exit")

        key = readchar.readkey()
        if key in (readchar.key.UP, 'w'):
            index = (index - 1) % 5
        elif key in (readchar.key.DOWN, 's'):
            index = (index + 1) % 5
        elif key in (readchar.key.ENTER, '\r', '\n'):
            choice = str(index + 1)
            return choice
        clearMenu(5)


def addTask():
    cont = False
    print()
    day = input("Day: ")
    if "-" in day:
        day = day.split("-")
        day = [inputDay(d) for d in day]
        for d in day:
            if d == -1:
                cont = True
        day = range(day[0], day[1] + 1)
    else:
        day = inputDay(day)
        if day == -1:
            cont = True
        day = [day]  
    
    time = input("Time: ")
    con = False
    if "-" in time:
        time = time.split("-")
        time = [inputTime(t) for t in time]
        for t in time:
            if t == -1:
                cont = True
        time = range(time[0], time[1] + 1)
    else:
        time = inputTime(time)
        if time == -1:
            cont = True
        time= range(time, time + 1)
    if cont:
        input()
        print()
        print(Fore.RED + "Please enter a valid time." + Style.RESET_ALL, end="")
        

    task = input("Task: ")
    while len(task) > 13:
        task = input("Task" + Fore.LIGHTRED + " (max 13 chars):" + Style.RESET_ALL)
    
    for t in time:
        for d in day:
            schedule[d][t] = task

    set_json("SCHEDULE", schedule)

    print()
    print("\033c", end="")


def settings():
    indexSetting = 0
    choiceSetting = -1
    line = 6
    global h24, start, end, alignment
    while True:
        clearMenu(line)
        line = 6
        print("Back\n" if indexSetting != 0 else "<Back\n", end="")  
        print("Settings:")

        print(f" ● Add Time : " if indexSetting != 1 else f"<●>Add Time : ")   

        print("<●>" if indexSetting == 2 else " ● ", end="")
        print("Time Range: " + Fore.MAGENTA, end="")
        if h24:
            print(f"{start}:00 - {end}:00")
        else:
            print(f"{str(start)+':00 AM' if start < 12 else str(start - 12)+':00 PM'} - {str(end)+':00 AM' if end < 12 else str(end - 12)+':00 PM'}")
        print(Style.RESET_ALL, end="")

        print(f"{'<●>' if indexSetting == 3 else ' ● '}AM/PM: {Fore.RED + 'OFF' + Style.RESET_ALL if h24 else Fore.CYAN + 'ON' + Style.RESET_ALL}")

        print(f" ● Alignment: {Fore.MAGENTA + 'Centered' + Style.RESET_ALL if alignment else Fore.MAGENTA + 'Left' + Style.RESET_ALL}" if indexSetting != 4 else f"<●>Alignment: {Fore.MAGENTA + 'Centered' + Style.RESET_ALL if alignment else Fore.MAGENTA + 'Left' + Style.RESET_ALL}")

        key = readchar.readkey()
        if key == readchar.key.UP or key == 'w':
            indexSetting = (indexSetting - 1) % 5
        elif key == readchar.key.DOWN or key == 's':
            indexSetting = (indexSetting + 1) % 5
        elif key == readchar.key.ENTER or key == '\r' or key == '\n':
            choiceSetting = str(indexSetting)
        elif key == readchar.key.ESC:
            break

        if choiceSetting == '0':
            break

        elif choiceSetting == '1':
            time = input()

        elif choiceSetting == "2":
            tstart=start
            tend=end

            print()
            start = input("Start: ")
            start = inputTime(start)
            if(start==-1):
                start=tstart
                input()
                print()
                print(Fore.LIGHTRED_EX + "Please enter a valid time." + Style.RESET_ALL, end="")

            end = input("End: ")
            end = inputTime(end)
            if(end==-1):
                end=tend
                input()               
                print()
                print(Fore.LIGHTRED_EX + "Please enter a valid time." + Style.RESET_ALL, end="")

            if start>end:
                print()
                print(Fore.LIGHTRED_EX + "Please enter a valid interval." + Style.RESET_ALL)
                start=tstart
                end=tend

            set_json("START", str(start))
            set_json("END", str(end))
            
            line = 0
            showSchedule()

        elif choiceSetting == "3":
            h24 = not h24
            set_json("H24", str(h24))
            line = 0
            showSchedule()

        elif choiceSetting == "4":
            alignment = not alignment
            set_json("ALIGNMENT", str(alignment))
            line = 0
            showSchedule()

        choiceSetting = -1


def main():
    global schedule, start, end, h24, allignment
    while True:
        showSchedule()
        choice = showMenu()

        if choice == "1":
            addTask()

        elif choice == "2":
            settings()

        elif choice == "3":
            clearMenu(6)
            print("<Back")
            print(Fore.LIGHTYELLOW_EX + "How to use the schedule manager:" + Style.RESET_ALL)
            print("1. To add or remove a task.")
            print("   - Enter the day(for example: Monday, mo, monday, MO, 1)")
            print("   - Enter the time(for example: 1, 1pm, 1aM, 1:00, 1:00pm)")
            print("   - If you want you can place a '-' between two times or day to select more than one")
            print("   - Enter the task name (max 13 characters)")
            print("2. To modify how the schedule display.")
            print("   - Enter a start and an end time to change the range.")
            print("   - Enter to toggle AM/PM mode.")
            print("   - Enter to toggle task alignment.")
            print("3. To view this menu.")
            print("4. To reset the schedule.")
            print("5. To exit.")
            input()

        elif choice == "4":
            print()
            reset = input(Fore.YELLOW + "Are you sure you want to reset? (y/n): ")
            print(Style.RESET_ALL)
            if reset.lower() == "y":
                schedule = [[None for _ in range(24)] for _ in range(7)]
                start, end = 0, 23
                h24 = True
                alignment = False

                set_json("SCHEDULE", schedule)
                set_json("START", str(start))
                set_json("END", str(end))
                set_json("H24", str(h24))
                set_json("ALIGNMENT", str(alignment))

        elif choice == "5":
            sys.exit(0)
        else:
            print(Fore.LIGHTRED_EX + "Please enter a valid option." + Style.RESET_ALL, end="")

            input()
            continue


