
import os

def send_sms(phone_number):
    message = "I’m in danger. Please help! - SheSafe App"
    os.system(f'adb shell am start -a android.intent.action.SENDTO -d sms:{phone_number} --es sms_body "{message}" --ez exit_on_sent true')

def make_call(phone_number):
    os.system(f'adb shell am start -a android.intent.action.CALL -d tel:{phone_number}')
