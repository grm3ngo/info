import re
import random
import string
import phonenumbers
from faker import Faker
from user_agent import generate_user_agent as ua_generate

fake = Faker()

def load_file(filename):
    with open(filename, 'r') as file:
        return [line.strip() for line in file]

def generate_password():
    return fake.password(length=7, special_chars=False).capitalize() + "@"

def generate_email(username):
    domains = ["gmail.com"]
    separators = ["", ".", "_"]
    suffix = random.choice(string.ascii_lowercase)
    number = random.randint(10, 9999)
    word = re.sub(r'[^a-z0-9]', '', fake.word()) or "mail"
    local_part = f"{username}{random.choice(separators)}{word}{random.choice(separators)}{number}{suffix}".lower()
    local_part = re.sub(r'[^a-z0-9._-]', '', local_part)
    return f"{local_part}@{random.choice(domains)}"

def validate_email(email):
    email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(email_regex, email) is not None

def generate_user_agent():
    for _ in range(20):
        ua = ua_generate(os='win')
        match = re.search(r"Chrome/(\d+)\.\d+\.\d+\.\d+", ua)
        if "Windows NT" not in ua:
            continue
        if match and match.group(1) == "130":
            return ua

    win_platforms = [
        "Windows NT 10.0; Win64; x64",
        "Windows NT 10.0; WOW64",
        "Windows NT 10.0"
    ]
    chrome_major = 130
    chrome_build = random.randint(6400, 6999)
    chrome_patch = random.randint(0, 200)
    ua_template = (
        "Mozilla/5.0 ({platform}) AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/{major}.0.{build}.{patch} Safari/537.36"
    )
    return ua_template.format(
        platform=random.choice(win_platforms),
        major=chrome_major,
        build=chrome_build,
        patch=chrome_patch
    )

def generate_valid_us_phone(max_attempts=20):
    """
    Build a NANP-style number and verify it with libphonenumber.
    Returns a 10 digit US number string or None if generation fails.
    """
    for _ in range(max_attempts):
        area_code = random.randint(200, 999)
        if area_code % 100 == 11:  # avoid service-style N11 codes
            continue

        central_office = random.randint(200, 999)
        if central_office % 100 == 11:
            continue

        line_number = random.randint(0, 9999)
        candidate = f"+1{area_code}{central_office}{line_number:04d}"

        try:
            parsed = phonenumbers.parse(candidate, "US")
        except phonenumbers.NumberParseException:
            continue

        if phonenumbers.is_valid_number(parsed):
            return f"{parsed.national_number:010d}"

    return None

def generate_random_string(_state=None, _states_to_search=None):
    number = random.randint(10, 99999)
    letter = random.choice(string.ascii_lowercase)
    return f"{number}{letter}"

def is_valid_address_item(item):
    required_fields = ['Street', 'BuildingNumber', 'City', 'ProvinceName', 'Province', 'PostalCode']
    return all(field in item for field in required_fields)
