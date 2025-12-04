from flask import Flask, jsonify, request
from faker import Faker
import random
import logging
from utils import load_file, generate_password, generate_email, validate_email, generate_user_agent, generate_valid_us_phone
from address import get_address

app = Flask(__name__)
app.config['JSONIFY_PRETTYPRINT_REGULAR'] = True
fake = Faker()
port = 3000

API_KEYS = load_file('api_keys.txt')

logging.basicConfig(level=logging.DEBUG, format='%(levelname)s - %(message)s')
logging.getLogger("urllib3").setLevel(logging.CRITICAL)

@app.route('/')
async def generate_user():
    max_attempts = 5

    state = request.args.get('state', 'NC')

    for attempt in range(max_attempts):
        try:
            first_name = fake.first_name().lower().replace(r'[^a-z]', '')
            last_name = fake.last_name().lower().replace(r'[^a-z]', '')
            username = f"{first_name}.{last_name}"
            password = generate_password()
            mail = generate_email(username)

            while not validate_email(mail):
                mail = generate_email(username)

            phone = generate_valid_us_phone()
            if not phone:
                logging.error('Failed to generate a valid US phone number')
                continue
            guid = fake.uuid4().lower()
            user_agent = generate_user_agent()

            address_info = await get_address(state)
            if not address_info:
                logging.error('Failed to retrieve address')
                return jsonify({'error': 'Failed to retrieve address'}), 500

            user = {
                'first_name': first_name,
                'last_name': last_name,
                'username': username,
                'password': password,
                'mail': mail,
                'phone': phone,
                'guid': guid,
                'user_agent': user_agent,
                **address_info
            }

            if all(user.values()):
                user_items = list(user.items())
                random.shuffle(user_items)
                shuffled_user = dict(user_items)

                return jsonify(shuffled_user)
        except Exception as e:
            logging.error(f'Error generating user: {e}')
            return jsonify({'error': 'Error generating user'}), 500

    logging.error('Failed to generate user after multiple attempts')
    return jsonify({'error': 'Failed to generate user after multiple attempts'}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=port)
