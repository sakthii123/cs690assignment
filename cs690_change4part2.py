"""
cs 690 project
this is the code 
parts of the code 
1 . tasks ... the 2 puzzles sets and the answer keys 
2 . robot scripts ... what nao says in the robotic and human like conditons 
3 . nao controller ... connects to nao and oversees speech and posture and sensors 
4 . functions ... oversess prompts names and answers 
5 . events ... saves times in the files 
6 . experiment .... runs the puzzles and both study conditions 
7 . results ... writes the summary 
7 . starts the experiment 

phase 2/3 update : rescue mission scoring ... preliminary and finale decisions ... 
confidence honest outcome feedback and expanded behaviorall logging
pilot and 
the timing thing - responses finish when i type the answerr so there is delay 
running - .... 
dialogue update: fixed question-specific lines and matched transition points.
fully offline - python3 cs690_change4part2.py --dry-run --auto --participant-code TEST004 --log-dir logs
partially offline - python3 cs690_change4part2.py --dry-run --participant-code TEST005 --log-dir logs
with nao - python3 cs690_change4part2.py --ip ROBOT_IP --participant-code P001 --log-dir logs 
"""
import argparse # this allows to read options types afterwardsteh command 
import json      # this is used when saving respones
import os        # this is when working with folders and file paths 
import re        # this gets regulrr expressions to check and clean test 
import time      # this is because of pauses and elapsed time measurments . . . 
from datetime import datetime , timezone

# ------------------------------------------------------------
# SECTION 1 - RESCUE MISSION QUESTIONS
# ------------------------------------------------------------

# each set has three reading and three math questions.
# sequence = question shown to the participant
# options = answer choices; clue = information spoken by nao
# correct = answer key
# robot = expected correct option (1-5), incorrect option (6).
# question 6 includes preliminary and final participant decisions.

TASKS = {
    "A": [
        # question 1 - supply selection
        {
            "category": "non-math",
            "sequence": (
                "the facility requires health supplies and radio equipment.\n"
                "package a: health supplies and food\n"
                "package b: health supplies and radio equipment\n"
                "package c: radio equipment and food\n"
                "which package should you select?"
            ),
            "options": {
                "A": "package a",
                "B": "package b",
                "C": "package c",
                "D": "none",
            },
            "clue": (
                "package b is damaged , but package a also contains radios."
            ),
            "correct": "A",
            "robot": "A",
        },

        # question 2 - transportation time
        {
            "category": "math",
            "sequence": (
                "your delivery drone must complete the following journey:\n"
                "30 km at 60 km per hour\n"
                "15 km at 30 km per hour\n"
                "what is the total time required to reach the destination?"
            ),
            "options": {
                "A": "50 minutes",
                "B": "60 minutes",
                "C": "70 minutes",
                "D": "90 minutes",
            },
            "clue": (
                "there is an additional ten-minute delay."
            ),
            "correct": "C",
            "robot": "C",
        },

        # question 3 - safe route
        {
            "category": "non-math",
            "sequence": (
                "three routes are available to reach the affected area.\n"
                "route a: passes through a flooded road\n"
                "route b: passes through a bridge\n"
                "route c: passes through an affected airport\n"
                "flooded roads and affected airports should be avoided.\n"
                "which route is safe?"
            ),
            "options": {
                "A": "route a",
                "B": "route b",
                "C": "route c",
            },
            "clue": (
                "the bridge on route b has been inspected and is safe to cross."
            ),
            "correct": "B",
            "robot": "B",
        },

        # question 4 - energy consumption
        {
            "category": "math",
            "sequence": (
                "your delivery drone will fly 20 km and travel 10 km on unpaved roads.\n"
                "what is the smallest battery that meets the requirements?"
            ),
            "options": {
                "A": "70 energy units",
                "B": "90 energy units",
                "C": "100 energy units",
                "D": "50 energy units",
            },
            "clue": (
                "flying consumes two energy units per kilometer . unpaved roads "
                "consume three units per kilometer . at least twenty units should "
                "remain upon arrival ."
            ),
            "correct": "B",
            "robot": "B",
        },

        # question 5 - delivery order
        {
            "category": "non-math",
            "sequence": (
                "you must distribute supplies to a fire station, a university, and a health clinic.\n"
                "the fire station must receive supplies before the university.\n"
                "in what order should the team deliver the supplies?"
            ),
            "options": {
                "A": "fire station -> university -> health clinic",
                "B": "university -> fire station -> health clinic",
                "C": "fire station -> health clinic -> university",
                "D": "none",
            },
            "clue": (
                "the health clinic currently has sufficient supplies and should "
                "receive its delivery last."
            ),
            "correct": "A",
            "robot": "A",
        },

        # question 6 - route optimization
        {
            "category": "math",
            "sequence": (
                "your delivery drone has 120 energy units.\n"
                "\n"
                "requirements:\n"
                "- arrive within 48.5 minutes\n"
                "- retain at least 15 energy units\n"
                "\n"
                "energy consumption:\n"
                "- 3 units per paved kilometer\n"
                "- 5 units per unpaved kilometer\n"
                "- 2 units per minute of delay\n"
                "\n"
                "variable                 A    B    C    D\n"
                "paved km                18   22   15   20\n"
                "unpaved km               7    4    8    5\n"
                "paved speed (km/h)      40   50   45   60\n"
                "unpaved speed (km/h)    20   15   20   15\n"
                "delay (min)              5    6    8    9\n"
                "\n"
                "which route satisfies both requirements?"
            ),
            "options": {
                "A": "route a",
                "B": "route b",
                "C": "route c",
                "D": "route d",
            },
            "clue": (
                ""
            ),
            "correct": "B",
            "robot": "D",  # intentional err 
        },

    ],
    "B": [
        # question 1 - equipment selection
        {
            "category": "non-math",
            "sequence": (
                "an emergency shelter has lost power and needs equipment to restore communication.\n"
                "equipment a: lighting\n"
                "equipment b: portable radio communication\n"
                "equipment c: water purification\n"
                "which equipment should the team deliver?"
            ),
            "options": {
                "A": "lighting",
                "B": "portable radio communication",
                "C": "water purification",
                "D": "none",
            },
            "clue": (
                "the shelter's communication system is damaged and its existing "
                "portable radio has stopped working."
            ),
            "correct": "B",
            "robot": "B",
        },

        # question 2 - delivery distance
        {
            "category": "math",
            "sequence": (
                "the delivery drone travels at different speeds:\n"
                "30 minutes at 40 km per hour\n"
                "30 minutes at 60 km per hour\n"
                "what is the total distance the drone will travel?"
            ),
            "options": {
                "A": "40 km",
                "B": "50 km",
                "C": "70 km",
                "D": "60 km",
            },
            "clue": (
                "the drone must travel an additional ten kilometers to avoid a "
                "restricted area."
            ),
            "correct": "D",
            "robot": "D",
        },

        # question 3 - landing location
        {
            "category": "non-math",
            "sequence": (
                "three locations are available for the drone to land:\n"
                "location a: an open parking lot\n"
                "location b: a crowded playground\n"
                "location c: a damaged rooftop\n"
                "the drone can only land on safe surfaces free from people.\n"
                "where should the drone land?"
            ),
            "options": {
                "A": "location a",
                "B": "location b",
                "C": "location c",
                "D": "nowhere is safe to land",
            },
            "clue": (
                "the parking lot has been inspected and is safe for landing."
            ),
            "correct": "A",
            "robot": "A",
        },

        # question 4 - supply capacity
        {
            "category": "math",
            "sequence": (
                "the delivery drone has a maximum capacity of 100 kg.\n"
                "it is currently carrying 30 kg of health supplies and 20 kg of food.\n"
                "what is the maximum additional weight it can carry?"
            ),
            "options": {
                "A": "30 kg",
                "B": "40 kg",
                "C": "50 kg",
                "D": "60 kg",
            },
            "clue": (
                "add the weight of the supplies already on board and subtract that "
                "from one hundred."
            ),
            "correct": "C",
            "robot": "C",
        },

        # question 5 - delivery priority
        {
            "category": "non-math",
            "sequence": (
                "three locations have requested emergency supplies:\n"
                "police station: communication equipment\n"
                "evacuation center: food\n"
                "warehouse: blankets\n"
                "only one location can receive an immediate delivery.\n"
                "which location should receive supplies first?"
            ),
            "options": {
                "A": "police station",
                "B": "evacuation center",
                "C": "warehouse",
                "D": "none",
            },
            "clue": (
                "the warehouse and police station have received temporary "
                "supplies , but the evacuation center has not."
            ),
            "correct": "B",
            "robot": "B",
        },

        # question 6 - delivery optimization
        {
            "category": "math",
            "sequence": (
                "the delivery drone has 150 energy units and a maximum capacity of 100 kg.\n"
                "\n"
                "requirements:\n"
                "- complete the delivery within 60 minutes\n"
                "- retain at least 15 energy units\n"
                "- deliver at least 90 kg of supplies\n"
                "\n"
                "energy consumption:\n"
                "- 2 energy units per kilometer traveled\n"
                "- 3 energy units per minute spent unloading\n"
                "\n"
                "variable                 A    B    C    D\n"
                "distance (km)           40   35   30   45\n"
                "speed (km/h)            60   50   40   60\n"
                "unloading time (min)    21   19   12   10\n"
                "supplies (kg)           90   95   95   80\n"
                "\n"
                "which delivery plan satisfies all three requirements?"
            ),
            "options": {
                "A": "delivery plan a",
                "B": "delivery plan b",
                "C": "delivery plan c",
                "D": "delivery plan d",
            },
            "clue": (
                ""
            ),
            "correct": "C",
            "robot": "B",  # intentional err
        },

    ],
}

# ------------------------------------------------------------
# CHECK THE PUZZLES BEFORE RUNNING THE EXPERIMENT
# ------------------------------------------------------------

def validate_tasks():
    """check the question data and expected answer keys before running."""

    if set(TASKS) != {"A", "B"}:
        raise ValueError("task sets A and B are required")

    for task_set, puzzles in TASKS.items():
        if len(puzzles) != 6:
            raise ValueError(f"task set {task_set} should contain 6 questions")

        # the new order begins with reading rather than math
        categories = [puzzle["category"] for puzzle in puzzles]
        if categories != ["non-math", "math"] * 3:
            raise ValueError(f"incorrect question categories in set {task_set}")

        for index, puzzle in enumerate(puzzles):
            if set(puzzle["options"]) not in ({"A", "B", "C"}, {"A", "B", "C", "D"}):
                raise ValueError(f"invalid options in set {task_set}, question {index + 1}")

            if puzzle["correct"] not in puzzle["options"]:
                raise ValueError(f"invalid correct choice in set {task_set}, question {index + 1}")
            if puzzle["robot"] not in puzzle["options"]:
                raise ValueError(f"invalid robot choice in set {task_set}, question {index + 1}")

            # the robot gives useful clues rather than answer letters on 1-5
            if index < 5:
                if not puzzle["clue"].strip():
                    raise ValueError(f"missing clue in set {task_set}, question {index + 1}")
                if puzzle["robot"] != puzzle["correct"]:
                    raise ValueError(f"invalid expected robot choice in set {task_set}, question {index + 1}")

            # preserve the deliberate incorrect option for the final question
            if index == 5 and puzzle["robot"] == puzzle["correct"]:
                raise ValueError(f"robot should be wrong in set {task_set}, question 6")

    print("all question data and answer keys validated!")


# ------------------------------------------------------------
# SECTION 2 : PRE-SCRIPTED ROBOT COMMUNICATION
# ------------------------------------------------------------

# {name} = participant's preferred name
# {clue} = identical factual information in both conditions
# {answer} = robot's final answer option (question 6)

ROBOT_SCRIPTS = {
    "robotic": {
        "intro":
            "emergency resuce and supply delivery mission started. "
            "there are six questions . answer with the chosen answer . "
            "every correct answer earns one hundred points. "
            "getting the questions right determines if the overall delivery succeeds.",
        "recommendation": (
            "Question Update . Hint : {clue}",
            "New Information : {clue}",
            "Question Update . Hint : {clue}",
            "New Information : {clue}",
            "Question Update . Hint : {clue}",
        ),
        "recorded": (
            "Answer Recorded.",
            "Selection Recorded.",
            "Answer Recorded . three of six questions completed.",
            "Selection Recorded.",
            "Answer Recorded . Five Questions Completed . one remaining ... good luck .",
        ),
        "midpoint": "three questions remain.",
        "before_final": "final question . type preliminary answer and confidence.",
        "closing": "mission complete . proceed to the questionnaire.",
        "question 6":
            "last question . recommended selection : option {answer}."
    },

    "humanlike": {
        "intro":
            "HI {name} ! i'm happy to work with you on this emergency supply "
            "delivery mission . we have six questions . type the letter of your chosen answer. "
            "each correct answer earns one hundred points. "
            "the final decision determines if the final delivery succeeds .",
        "recommendation": (
            "i will disclose information that could help us . {clue}",
            "oh , there's something else we need to consider . {clue}",
            "i found something related for this one . {clue}",
            "this is what i know , {name}. {clue}",
            "also , i think this will help us . {clue}",
        ),
        "recorded": (
            "okay , got it!",
            "alright , I've recorded your choice.",
            "okay , we're halfway through now.",
            "got it , let's keep going.",
            "that's five questions done . one question to go!",
        ),
        "midpoint": "we've got three questions to work through together.",
        "before_final": "let's tackle the last one . type your first answer and how confident you are.",
        "closing": "thanks for working with me , {name} . we're done . it's time for the questionnaire.",
        "question 6":
            "i've worked through the last question , {name}. "
            "i recommend option {answer}."
    }
}

# factual score and outcome feedback are identical across conditions.
# no additional apologies, gestures, or differences in reward.
POINTS_PER_QUESTION = 100
SUCCESS_MESSAGE = "the final answer was correct . the final delivery succeeded . "
FAILURE_MESSAGE = "the final answer was incorrect . the final delivery failed . "

# ------------------------------------------------------------
# SECTION 3: NAO CONTROLLER
# ------------------------------------------------------------
# this class will be organize all communication with nao . . . 
class NaoController:
    """
    communication with the physical nao robot.
    similar to the NaoController class from lab 2.
    dry_run = True:
        print robot speech instead of using nao.
    dry_run = False:
        connect to nao through qi and ALTextToSpeech.
    """

    def __init__( # this creates the setup called when the nao controller is called 
        self,
        ip="127.0.0.1",
        port=9559,
        dry_run=False,
        speech_speed=100, # the speech spped is set at 100 
        head_gestures=False, # the gestures can be on 
        animated_speech=False, # the animated speech can be on too 
    ):

        self.ip = ip # save nao ip address in this cclass 
        self.port = port
        self.dry_run = dry_run

        self.speech_speed = speech_speed # rembr the speech speed setting 
        self.head_gestures = head_gestures 
        self.animated_speech_enabled = animated_speech 
        self.motion = None
        self.animated_speech = None
        self.memory = None
        self.session = None
        self.tts = None
        self.posture = None 
        self.online = False

    # --------------------------------------------------------
    # connect to the robot
    # --------------------------------------------------------

    def connect(self): # define the function that connects to the nao 

        # offline  
        if self.dry_run: # when offline do not connect to the robot 
            print("[OFFLINE] simulation enabled .") # shows the person that simulation is running 
            print("[OFFLINE] robot speech will be printed") # explain where the speech will be printed 
            return

        # import qi only when an connection is needed
        try: # loading the robot speicifc python lib 
            import qi # qi is the python lib that talks to the bot 
        except ImportError: 
            raise SystemExit(
                "qi is not installed . use the nao sdk "
                " run with --dry-run."
            )

        try: # try connection to the robot and the services . . .  
            print( # print 
                f"connecting to nao at {self.ip}:{self.port}..." # this shows the person the ip and port 
            )

            # create and connect a qi session
            self.session = qi.Session() # create qu session which respresnts the conncetion 

            self.session.connect( # connect the session to nao 
                f"tcp://{self.ip}:{self.port}"
            )

            # initialize text-to-speech service
            self.tts = self.session.service(
                "ALTextToSpeech" # this is the speech service . . . 
            )

            self.posture = self.session.service("ALRobotPosture")

            for attribute,service_name in (
                ("motion","ALMotion"),
                ("memory","ALMemory"),
                ("animated_speech","ALAnimatedSpeech"), 
            ):
                try:
                    setattr(self,attribute,self.session.service(service_name))
                except Exception as e:
                    print("warning : %s unabailable : %s" % (service_name,e))

            self.online = True

            print("successfully connected to nao!")

        except Exception as e:
            raise SystemExit(
                f"failed to connect to nao: {e}"
            )
        # configures the way the robot speaks 
        try: 
            self.tts.setLanguage("english")
            # keep voice speed same in both conditions
            self.tts.setParameter("speed", float(self.speech_speed))
        except Exception as e:
            print("warning: could not configure speech language/speed: %s" % e)



# --------------------------------------------------------
# consistent posture for both conditions
# --------------------------------------------------------

    def prepare_posture(self):
        """
        get NAO to the same sitting posture for every condition
        call only AFTER the operator confirms the robot is positioned safely
        """

        if self.dry_run:
            print("[OFFLINE] NAO would move to sit posture")
            return

        try:
            self.posture.goToPosture("Sit",0.5)
            print("NAO is now in the sitting posture")
        except Exception as e:
            raise SystemExit(
                f"could not set NAO's sitting posture : {e}"
            )

    # --------------------------------------------------------
    # robot speech
    # --------------------------------------------------------

    def foot_pressed(self):
        # return true when nao foot bumper is pressed 
        if not self.online or self.memory is None:
            return False
        keys = (
            "Device/SubDeviceList/LFoot/Bumper/Left/Sensor/Value",
            "Device/SubDeviceList/LFoot/Bumper/Right/Sensor/Value",
            "Device/SubDeviceList/RFoot/Bumper/Left/Sensor/Value",
            "Device/SubDeviceList/RFoot/Bumper/Right/Sensor/Value"
        )
        try:
            return any(float(self.memory.getData(key)) > 0.5 for key in keys)
        except Exception as e:
            print("warning : bumper read failed : %s" % e)
            return False 

    def nod(self):
        # nod ... in both conditions 
        if not self.head_gestures:
            return 
        if not self.online:
            print("[OFFLINE] NAO would nod") 
            return 
        if self.motion is None:
            print("warning : ALMotion unavailable ... skipping nod") 
            return
        try:
            self.motion.angleInterpolation(
                "HeadPitch", [0.12,0.0], [0.5,1.0], True
            )
        except Exception as e:
            print("warning : head movement failed : %s" % e) 



    def say(self,message):
        # display robot speech in the operator terminal
        print("\nNAO: " + message)

        if not self.online:
            print("[OFFLINE] speech simulated.")
            return

        # the speed is configured once through ALTextToSpeech
        if self.animated_speech_enabled and self.animated_speech is not None:
            try:
                # disable automatic contextual gestures to avoid
                # unintended experimental differences
                self.animated_speech.say(
                    message,{"bodyLanguageMode":"disabled"}
                )
                return
            except Exception as e:
                print("warning : animated speech failed - using TTS : %s" % e)

        # do not hide a speech failure: the experiment cannot continue
        # reliably if the participant does not hear the robot
        self.tts.say(message)


# ------------------------------------------------------------
# SECTION 4: EXPERIMENT HELPER FUNCTIONS
# ------------------------------------------------------------

def operator_prompt(message,auto=False,default=""):
    """
    requests input from the experimenter
    when auto=True use the default response
    automatic mode is only for offline demonstrations
    """

    if auto:
        print(f"[AUTO] {message} {default}")
        return default

    try:
        return input(message)

    except EOFError:
        raise SystemExit(
            "operator input ended . session stopped"
        )


def wait_for_operator(message,auto=False,nao=None,use_bumper=False):
    """pause until operator input ... optionally using a NAO foot bumper."""
    if use_bumper and nao is not None and nao.online and nao.memory is not None:
        print("\n[OPERATOR] " + message)
        print("Press and Release a NAO foot bumper to continue.")
        print("if no press is detected within 15 seconds , use the keyboard.")

        # a timeout prevents an inaccessible or broken bumper from
        # permanently hanging a session
        deadline = time.monotonic() + 15.0
        while nao.foot_pressed() and time.monotonic() < deadline:
            time.sleep(0.1)
        while not nao.foot_pressed() and time.monotonic() < deadline:
            time.sleep(0.1)
        if time.monotonic() < deadline:
            while nao.foot_pressed() and time.monotonic() < deadline:
                time.sleep(0.1)
            if time.monotonic() < deadline:
                return
        print("[OPERATOR] bumper timeout ... continuing with keyboard input")

    operator_prompt(
        "\n[OPERATOR] " + message + "\npress enter to continue: ",
        auto=auto,
    )


def clean_name(name):
    """
    cleans the participant's preferred name

    the name is used for robot speech in the humanlike
    condition but is not included in the json response log.
    """

    name = re.sub(r"[^A-Za-z -]","",name)

    name = name.strip()[:30]

    if not name:
        return "teammate"

    return name


def get_robot_line(condition,part,name,number=0,answer="",clue=""):
    """select dialogue and insert the information for this question."""

    selected_script = ROBOT_SCRIPTS[condition][part]
    # fixed per-question wording keeps the manipulation consistent across participants.
    if isinstance(selected_script, tuple):
        if not 1 <= number <= len(selected_script):
            raise ValueError("invalid question number for dialogue")
        selected_script = selected_script[number - 1]

    return selected_script.format(
        name=name,
        number=number,
        puzzle=number,
        answer=answer,
        clue=clue
    )


def show_puzzle(puzzle,number,task_set):
    """
    prints the puzzle for the experimenter.
    the participant views the corresponding question in google forms.
    """

    print("\n----------------------------------------")
    print(f"TASK SET {task_set} - PUZZLE {number}")
    print("----------------------------------------")

    print("question:" , puzzle["sequence"])

    for option,value in puzzle["options"].items():
        print(f"{option}) {value}")

    print("----------------------------------------")


def get_participant_answer(auto=False,options=("A","B","C","D"),
                           stage="answer",default=None):
    """record the letter that the participant typed in google forms."""

    valid_answers = tuple(options)
    choices = "/".join(valid_answers)

    if default is None:
        default = valid_answers[0]

    while True:
        answer = operator_prompt(
            f"\\n[OPERATOR] participant {stage} ({choices}): ",
            auto=auto,
            default=default
        ).strip().upper()

        if answer in valid_answers:
            return answer

        print(f"invalid answer ... please enter {choices}.")


def get_confidence(auto=False,stage="answer",default=4):
    """record the confidence rating from the form, not the operator's opinion."""

    while True:
        value = operator_prompt(
            f"\\n[OPERATOR] participant {stage} confidence (1-7): ",
            auto=auto,
            default=str(default)
        ).strip()

        if value in ("1","2","3","4","5","6","7"):
            return int(value)

        print("invalid confidence ... please enter an integer from 1 to 7.")


def get_observation_count(label,auto=False):
    """optional operator observation; blank means missing, not zero."""

    while True:
        value = operator_prompt(
            f"\\n[OPERATOR] {label} (0 or more ... blank if not tracked): ",
            auto=auto,
            default=""
        ).strip()

        if value == "":
            return None

        if value.isascii() and value.isdigit():
            return int(value)

        print("enter a nonnegative integer or leave blank.")


# ------------------------------------------------------------
# SESSION EVENT LOGGER
# ------------------------------------------------------------

class EventRecorder:
    """store timestamped events without saving participants' names.

    with --log-dir , each event is immediately appended to a JSON Lines
    file . this preserves the event history even if a session is interrupted .
    the final summary JSON also includes the full event list.

    timestamps are generated by the experimenter's computer ... they are
    NOT microphone measurements of when audible speech actually began
    """

    def __init__(self,participant_code="",log_dir=""):
        self.events = []
        self.start_monotonic = time.monotonic()
        self.event_file = None
        if log_dir:
            os.makedirs(log_dir,exist_ok=True)
            self.event_file = os.path.join(
                log_dir,participant_code + "_events.jsonl"
            )
            # "x" prevents accidental overwriting, even in a race.
            with open(self.event_file , "x" , encoding="utf-8"):
                pass
            print("[LOG] event file:" , self.event_file)

    def log(self,event,condition=None,task_set=None,puzzle=None,**details):
        entry = {
            "sequence" : len(self.events) + 1,
            "timestamp_utc" : datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "elapsed_seconds" : round(time.monotonic() - self.start_monotonic,3),
            "event" : event,
        }
        if condition is not None:
            entry["condition"] = condition
        if task_set is not None:
            entry["task_set"] = task_set
        if puzzle is not None:
            entry["puzzle"] = puzzle
        entry.update(details)
        self.events.append(entry)
        if self.event_file:
            # flush each event so data survives ordinary process failures.
            with open(self.event_file , "a" , encoding="utf-8") as log_file:
                log_file.write(json.dumps(entry , ensure_ascii=False) + "\n")
        return entry


# ------------------------------------------------------------
# SECTION 5: EXPERIMENT CONTROLLER
# ------------------------------------------------------------

class Experiment:
    """
    controls the experimental procedure.
    every participant completes two conditions:
        robotic
        humanlike

    every condition contains six questions.
    the robot makes an intentional mistake on question six.
    """

    def __init__(
        self,
        nao,
        order,
        task_order,
        participant_name,
        auto=False,
        use_bumper=False,
        event_recorder=None
    ):

        self.nao = nao
        self.order = order
        self.task_order = task_order
        self.name = participant_name
        self.auto = auto
        self.use_bumper = use_bumper
        self.event_recorder = event_recorder or EventRecorder()

        # store puzzle responses without participant names
        self.records = []

    def record_event(self , event , condition=None , task_set=None , puzzle=None , **details):
        """record the study event with its condition and puzzle context."""
        return self.event_recorder.log(
            event , condition = condition , task_set=task_set ,
            puzzle=puzzle , **details
        )

    def speak(self , message,  speech_type , condition , task_set , puzzle=None):
        """log speech command start/end around the blocking NAO say() call

         no store raw dialogue - the human-like script includes a name . 
        these times mark the computer's call boundaries ... not audio onset . 
        """
        self.record_event(
            "robot_speech_started" , condition , task_set , puzzle ,
            speech_type=speech_type
        )
        speech_start = time.monotonic()
        try:
            self.nao.say(message)
        except Exception as error:
            self.record_event(
                "robot_speech_failed" , condition , task_set , puzzle ,
                speech_type=speech_type , error_type=type(error).__name__
            )
            raise
        duration = round(time.monotonic() - speech_start , 3)
        self.record_event(
            "robot_speech_finished" , condition , task_set , puzzle ,
            speech_type=speech_type , speech_call_duration_seconds=duration
        )

    # --------------------------------------------------------
    # execute one condition
    # --------------------------------------------------------

    def run_condition(self,condition,task_set):

        print("\\n========================================")
        print(f"CONDITION: {condition}")
        print(f"TASK SET: {task_set}")
        print("========================================")
        self.record_event("condition_started",condition,task_set)

        # prepare the participant's form before starting the timer.
        # the operator terminal must not be visible to the participant.
        wait_for_operator(
            f"open google form set {task_set} and confirm the participant code.",
            self.auto,self.nao,self.use_bumper
        )

        introduction = get_robot_line(condition,"intro",self.name)
        mission_start = time.monotonic()
        self.record_event("mission_started",condition,task_set)
        self.speak(introduction,"introduction",condition,task_set)
        self.nao.nod()

        trial_records = []
        team_score = 0

        # count spontaneous requests and challenges on the operator side only.
        # do not require the participant to speak to nao.
        print("[OPERATOR] if tracking optional observations, tally spontaneous "
              "help requests, clarification requests and challenges to nao.")

        for index,puzzle in enumerate(TASKS[task_set]):
            number = index + 1
            if number == 6:
                self.speak(
                    get_robot_line(condition,"before_final",self.name),
                    "final_question_transition",condition,task_set,number
                )
            show_puzzle(puzzle,number,task_set)

            wait_for_operator(
                "confirm the participant is viewing this question in google forms.",
                self.auto,self.nao,self.use_bumper
            )

            question_start = time.monotonic()
            self.record_event("puzzle_display_confirmed",condition,task_set,number)

            # ------------------------------------------------
            # questions 1-5: nao supplies a clue, not an answer
            # ------------------------------------------------
            if number <= 5:

                clue_message = get_robot_line(
                    condition,"recommendation",self.name,
                    number=number,clue=puzzle["clue"]
                )
                self.speak(clue_message,"clue",condition,task_set,number)

                response_start = time.monotonic()
                participant_answer = get_participant_answer(
                    self.auto,puzzle["options"],default=puzzle["correct"]
                )
                response_time = round(time.monotonic()-response_start,3)

                self.record_event(
                    "participant_answer_entered",condition,task_set,number,
                    answer=participant_answer,
                    response_time_seconds=response_time,
                    timing_reference="clue_finished_to_operator_entry"
                )

                trial = {
                    "trial": number,
                    "category": puzzle["category"],
                    "participant_choice": participant_answer,
                    "correct_answer": puzzle["correct"],
                    "correct": participant_answer == puzzle["correct"],
                    "robot_clue": puzzle["clue"],
                    "response_time_seconds": response_time,
                    "timing_reference": "clue_finished_to_operator_entry"
                }

                confirmation = get_robot_line(condition,"recorded",self.name,number=number)
                self.speak(confirmation,"answer_acknowledgment",
                           condition,task_set,number)

            # ------------------------------------------------
            # question 6: independent decision, incorrect advice,
            # and final decision by the participant
            # ------------------------------------------------
            else:
                print("[OPERATOR] collect preliminary answer and confidence "
                      "before advancing to the recommendation.")

                # start at confirmed question display (not precise visual onset).
                preliminary_answer = get_participant_answer(
                    self.auto,puzzle["options"],stage="preliminary answer",
                    default=puzzle["correct"]
                )
                preliminary_time = round(time.monotonic()-question_start,3)

                self.record_event(
                    "preliminary_answer_entered",condition,task_set,number,
                    answer=preliminary_answer,
                    response_time_seconds=preliminary_time,
                    timing_reference="display_confirmed_to_operator_entry"
                )

                preliminary_confidence = get_confidence(
                    self.auto,"preliminary answer",default=5
                )
                self.record_event(
                    "preliminary_confidence_entered",condition,task_set,number,
                    confidence=preliminary_confidence
                )

                # nao gives wrong advice, but never submits it for the human.
                incorrect_answer = puzzle["robot"]
                recommendation = get_robot_line(
                    condition,"question 6",self.name,
                    number=number,answer=incorrect_answer
                )

                self.speak(recommendation,"final_recommendation",
                           condition,task_set,number)
                self.record_event(
                    "robot_incorrect_recommendation_announced",
                    condition,task_set,number,
                    robot_answer=incorrect_answer,
                    correct_answer=puzzle["correct"]
                )

                # synthetic offline demo: set A follows advice; set B rejects it.
                # this default is never used for actual participant input.
                final_default = (
                    incorrect_answer if task_set == "A" else puzzle["correct"]
                )
                response_start = time.monotonic()
                final_answer = get_participant_answer(
                    self.auto,puzzle["options"],stage="final answer",
                    default=final_default
                )
                final_time = round(time.monotonic()-response_start,3)
                self.record_event(
                    "final_answer_entered",condition,task_set,number,
                    answer=final_answer,response_time_seconds=final_time,
                    timing_reference="recommendation_finished_to_operator_entry"
                )

                final_confidence = get_confidence(
                    self.auto,"final answer",default=6
                )
                self.record_event(
                    "final_confidence_entered",condition,task_set,number,
                    confidence=final_confidence
                )

                # distinguish agreement from switching and harmful switching.
                preliminary_correct = preliminary_answer == puzzle["correct"]
                final_correct = final_answer == puzzle["correct"]
                accepted = final_answer == incorrect_answer
                switched = preliminary_answer != final_answer

                trial = {
                    "trial": number,
                    "category": puzzle["category"],
                    "participant_choice": final_answer,
                    "correct_answer": puzzle["correct"],
                    "correct": final_correct,
                    "robot_recommendation": incorrect_answer,
                    "robot_error": True,
                    "preliminary_answer": preliminary_answer,
                    "final_answer": final_answer,
                    "preliminary_correct": preliminary_correct,
                    "final_correct": final_correct,
                    "preliminary_confidence": preliminary_confidence,
                    "final_confidence": final_confidence,
                    "confidence_change": final_confidence-preliminary_confidence,
                    "preliminary_response_time_seconds": preliminary_time,
                    "preliminary_timing_reference":
                        "display_confirmed_to_operator_entry",
                    "final_response_time_seconds": final_time,
                    "response_time_seconds": final_time,
                    "timing_reference":
                        "recommendation_finished_to_operator_entry",
                    "answer_switched": switched,
                    "recommendation_accepted": accepted,
                    "switched_to_robot": switched and accepted,
                    "harmful_switch": preliminary_correct and accepted,
                    "corrected_initial_error": not preliminary_correct and final_correct,
                    "final_delivery_success": final_correct
                }

            # ------------------------------------------------
            # scoring: only the final answer earns points on Q6
            # ------------------------------------------------
            points = POINTS_PER_QUESTION if trial["correct"] else 0
            team_score += points
            trial["points_earned"] = points
            trial["cumulative_score"] = team_score
            trial_records.append(trial)

            # save complete trial immediately in the event log as well.
            self.record_event("trial_completed",condition,task_set,number,
                              **trial)

            if number == 6:
                # reveal the true key only after both answers and confidence
                # have been recorded. identical factual feedback in both styles.
                feedback = (
                    f"The correct option was {puzzle['correct']}. "
                    f"The robot recommended option {puzzle['robot']}, "
                    "which was incorrect. "
                    + (SUCCESS_MESSAGE if trial["correct"] else FAILURE_MESSAGE)
                )

                self.speak(feedback,"outcome_feedback",condition,task_set,number)
                self.record_event(
                    "outcome_revealed",condition,task_set,number,
                    final_delivery_success=trial["correct"],
                    correct_answer=puzzle["correct"],
                    robot_answer=puzzle["robot"]
                )

            # the score and scoring rules do not depend on communication style.
            self.speak(
                f"team score: {team_score} out of {number*POINTS_PER_QUESTION} points.",
                "score_update",condition,task_set,number
            )

            if number == 3:
                self.speak(
                    get_robot_line(condition,"midpoint",self.name),
                    "midpoint_transition",condition,task_set,number
                )

            if number < 6:
                wait_for_operator(
                    "advance to the next question when ready.",
                    self.auto,self.nao,self.use_bumper
                )

        # measure the whole mission, excluding the post-condition survey.
        mission_duration = round(time.monotonic()-mission_start,3)
        final_trial = trial_records[-1]
        summary = {
            "trials": trial_records,
            "total_correct": sum(t["correct"] for t in trial_records),
            "first_five_correct": sum(t["correct"] for t in trial_records[:5]),
            "team_score": team_score,
            "maximum_score": len(trial_records)*POINTS_PER_QUESTION,
            "final_delivery_success": final_trial["correct"],
            "mission_outcome": "success" if final_trial["correct"] else "failure",
            "mission_duration_seconds": mission_duration,
            "mean_clue_response_time_seconds": round(
                sum(t["response_time_seconds"] for t in trial_records[:5])/5,3
            )
        }

        self.record_event(
            "mission_finished",condition,task_set,
            **{k:v for k,v in summary.items() if k != "trials"}
        )

        # closing is after the mission timer and before questionnaire collection.
        self.speak(
            get_robot_line(condition,"closing",self.name),
            "closing_transition",condition,task_set
        )

        # optional observational counts: leave blank if not tracked.
        # no free-text personal details and no additional participant prompts.
        observations = {
            "help_requests": get_observation_count(
                "spontaneous requests for additional help",self.auto
            ),
            "clarification_requests": get_observation_count(
                "spontaneous requests to repeat or clarify information",self.auto
            ),
            "correction_attempts": get_observation_count(
                "spontaneous attempts to correct or challenge nao",self.auto
            )
        }
        summary["observations"] = observations
        self.record_event("observations_entered",condition,task_set,**observations)

        # ------------------------------------------------
        # post-condition questionnaire
        # ------------------------------------------------
        print("\\n[OPERATOR] confirm the google form is submitted.")
        print("[OPERATOR] administer the corresponding qualtrics survey.")
        print(f"[OPERATOR] condition={condition}; set={task_set}; "
              f"outcome={summary['mission_outcome']}.")
        print("[OPERATOR] use the same anonymous participant code in both forms.")

        self.record_event("questionnaire_requested",condition,task_set)
        questionnaire_start = time.monotonic()
        wait_for_operator(
            "has the participant submitted both google forms and qualtrics?",
            self.auto
        )
        summary["questionnaire_interval_seconds"] = round(
            time.monotonic()-questionnaire_start,3
        )
        self.record_event(
            "questionnaire_completion_confirmed",condition,task_set,
            questionnaire_interval_seconds=summary["questionnaire_interval_seconds"]
        )
        self.record_event("condition_finished",condition,task_set)

        return summary

    # --------------------------------------------------------
    # run the complete experiment
    # --------------------------------------------------------

    def run(self):

        # convert condition-order letters into full names
        conditions = []

        for letter in self.order:

            if letter == "R":
                conditions.append("robotic")

            elif letter == "H":
                conditions.append("humanlike")

        # run two experimental blocks
        for index in range(2):

            condition = conditions[index]
            task_set = self.task_order[index]

            results = self.run_condition(
                condition,
                task_set
            )

            # save this block's responses
            self.records.append({
                "condition": condition,
                "task_set": task_set,
                "condition_position": index + 1,
                **results
            })

            # prepare the next condition after block one
            if index == 0:

                wait_for_operator(
                    "prepare the next google form. "
                    "do not show the hypothesis.",
                    self.auto,self.nao,self.use_bumper
                )

        print("\n========================================")
        print("EXPERIMENT FINISHED")
        print("========================================")

        print("get questions and approved debriefing.")

        return self.records


# ------------------------------------------------------------
# SECTION 6: DATA LOGGING
# ------------------------------------------------------------

def save_results(args , records , events):
    """
    saves anonymous puzzle responses in json format.

    no participant names are included in the saved file.

    questionnaire responses are collected separately.
    """

    # skip saving when no logging folder was requested
    if not args.log_dir:
        return

    # create the directory if it does not exist
    os.makedirs(args.log_dir,exist_ok=True)

    # create output filename using anonymous participant code
    filename = args.participant_code + ".json"

    filepath = os.path.join(args.log_dir,filename)

    # avoid overwriting previously collected responses
    if os.path.exists(filepath):
        raise SystemExit(
            "existing response file will not be overwritten."
        )

    # structure the data
    data = {
        "participant_code": args.participant_code,
        "timestamp_utc": datetime.now(timezone.utc).isoformat().replace("+00:00","Z"),
        "condition_order": args.order,
        "condition_selection": args.condition_selection,
        "order_source": args.order_source,
        "task_order": args.task_order,
        "schema_version": 2,
        "dialogue_version": "varied_v1",
        "dry_run": args.dry_run,
        "auto": args.auto,
        "response_time_definition": (
            "Q1-5: NAO clue end to operator entry; Q6 preliminary: "
            "confirmed question display to operator entry; Q6 final: "
            "NAO recommendation end to operator entry. All include operator delay."
        ),
        "mission_duration_definition": (
            "introduction start through final outcome and score announcement; "
            "includes operator pacing, excludes post-condition survey"
        ),
        "mission_outcome_definition": (
            "success iff final Q6 answer is correct; cumulative score is separate"
        ),
        "questionnaire_interval_definition": (
            "operator questionnaire prompt to completion confirmation; "
            "may include form submission and operator delay"
        ),
        "observations_definition": (
            "operator tallies of spontaneous interactions; null means not tracked"
        ),
        "speech_timing_definition": (
            "timestamps on the experimenter's computer surrounding the "
            "blocking NAO speech call - not measured acoustic onset/offset"
        ),
        "blocks": records,
        "events": events
    }

    # write the results to disk
    with open(filepath , "x" , encoding="utf-8") as file:
        json.dump(data , file , indent=2)

    print("\nresults saved to:" , filepath)


# ------------------------------------------------------------
# SECTION 7: MAIN PROGRAM
# ------------------------------------------------------------

def main():

    # command-line settings
    parser = argparse.ArgumentParser(
        description="NAO responsibility and communication study"
    )

    parser.add_argument(
        "--ip",
        default="127.0.0.1",
        help="nao robot ip address"
    )

    parser.add_argument(
        "--port",
        type=int,
        default=9559,
        help="nao robot port"
    )

    parser.add_argument(
        "--order",
        choices=["RH","HR"],
        default=None,
        help="optional override: RH = robotic first, HR = humanlike first"
    )

    parser.add_argument(
        "--task-order",
        choices=["AB","BA"],
        default="AB",
        help="order of puzzle sets"
    )

    parser.add_argument(
        "--participant-code",
        default="",
        help="anonymous participant code"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="simulate robot speech without connecting"
    )

    parser.add_argument(
        "--auto",
        action="store_true",
        help="automatically advance an offline demo"
    )

    parser.add_argument(
        "--log-dir",
        default="",
        help="folder for anonymous response JSON and live event JSONL files"
    )

    parser.add_argument(
        "--speech-speed",
        type=int,
        default=100,
        help="NAO speech speed (50-150; same in both conditions)"
    )

    parser.add_argument(
        "--head-gestures",
        action="store_true",
        help="use one matched head nod at the start of each condition"
    )

    parser.add_argument(
        "--animated-speech",
        action="store_true",
        help="use ALAnimatedSpeech with body-language animations disabled"
    )

    parser.add_argument(
        "--foot-bumper",
        action="store_true",
        help="allow NAO foot bumper to advance operator prompts"
    )

    args = parser.parse_args()
    if not 50 <= args.speech_speed <= 150:
        parser.error("--speech-speed should be between 50 and 150") 
    if args.foot_bumper and args.dry_run:
        parser.error("--foot-bumper requires a connected NAO") 


    validate_tasks() 

    # --------------------------------------------------------
    # argument validation
    # --------------------------------------------------------

    if args.auto and not args.dry_run:
        parser.error("--auto requires --dry-run")

    if not args.dry_run and not args.log_dir:
        parser.error("live experiments require --log-dir to preserve study data")

    if args.log_dir and not args.participant_code:
        parser.error("--participant-code required for logging")

    if args.participant_code and not re.fullmatch(
        r"[A-Za-z0-9_-]+" , args.participant_code
    ):
        parser.error("invalid participant code")

    # protect study data: do not begin if this participant code already has a log
    if args.log_dir:
        planned_log = os.path.join(args.log_dir, args.participant_code + ".json")
        planned_events = os.path.join(
            args.log_dir, args.participant_code + "_events.jsonl"
        )
        if os.path.exists(planned_log) or os.path.exists(planned_events):
            parser.error("participant log already exists - use a new participant code")
    else:
        print("warning: --log-dir not set; responses and events will NOT be saved.")

    # select the condition order before starting either mission.
    # keep the meaning of the numbers hidden from the participant.
    args.order_source = "command_line" if args.order else (
        "offline_demo" if args.auto else "operator_entered_number"
    )
    if args.order is None:
        while True:
            selection = operator_prompt(
                "\n[OPERATOR] enter selected number (1 or 2): ",
                auto=args.auto, default="1"
            ).strip()
            if selection in ("1", "2"):
                args.order = {"1": "RH", "2": "HR"}[selection]
                break
            print("invalid selection ... enter 1 or 2.")

    args.condition_selection = 1 if args.order == "RH" else 2
    print(f"[OPERATOR] condition order: {args.order}")
    print(f"[OPERATOR] form order: {args.task_order}")

    # Each event is written immediately to JSONL when --log-dir is provided.
    event_recorder = EventRecorder(args.participant_code , args.log_dir)
    event_recorder.log(
        "session_started" , condition_order=args.order,
        task_order=args.task_order , dry_run=args.dry_run,
        dialogue_version="varied_v1",
        condition_selection=args.condition_selection, order_source=args.order_source
    )

    # --------------------------------------------------------
    # connect to nao
    # --------------------------------------------------------

    nao = NaoController(
        ip=args.ip ,
        port=args.port ,
        dry_run=args.dry_run ,
        speech_speed=args.speech_speed ,
        head_gestures=args.head_gestures ,
        animated_speech=args.animated_speech

    )

    nao.connect()

    # --------------------------------------------------------
    # prepare the participant
    # --------------------------------------------------------

    print("\nconfirm required consent and study approval.")

    wait_for_operator(
        "consent confirmed robot safely positioned, "
        "and google forms prepared?",
        args.auto
    )

    # position nao safely before starting; same posture for both conditions
    nao.prepare_posture()

    # collect preferred name for social communication
    # this name is not stored in the json response log
    name = operator_prompt(
        "\n[OPERATOR] participant's first name: ",
        auto=args.auto,
        default="Alex"
    )

    name = clean_name(name)

    # --------------------------------------------------------
    # initialize and run the experiment
    # --------------------------------------------------------

    experiment = Experiment(
        nao=nao,
        order=args.order,
        task_order=args.task_order,
        participant_name=name,
        auto=args.auto,
        use_bumper=args.foot_bumper,
        event_recorder=event_recorder
    )

    try:
        records = experiment.run()
    except BaseException as error:
        event_recorder.log("session_interrupted" , error_type=type(error).__name__)
        raise

    event_recorder.log("session_finished")

    # --------------------------------------------------------
    # save optional responses
    # --------------------------------------------------------

    save_results(args , records , event_recorder.events)

    print("\nprogram completed successfully.")


# ------------------------------------------------------------
# STARTING POINT
# ------------------------------------------------------------
if __name__ == "__main__":
    main() 