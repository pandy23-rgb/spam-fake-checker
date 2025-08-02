from flask import Flask, request, jsonify, render_template
import phonenumbers
from phonenumbers import geocoder, carrier
import requests
import os

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/check', methods=['POST'])
def check_info():
    data = request.get_json()

    phone_result = ''
    location_result = ''
    website_result = ''

    # 1. Phone number validation
    phone = data.get('phone')
    if phone:
        try:
            parsed_number = phonenumbers.parse(phone)
            if phonenumbers.is_valid_number(parsed_number):
                country = geocoder.description_for_number(parsed_number, 'en')
                operator = carrier.name_for_number(parsed_number, 'en')
                phone_result = f"📞 Phone: {phone}\n🌍 Country: {country}\n📱 Carrier: {operator}\n✅ Status: Valid Number"
            else:
                phone_result = f"📞 Phone: {phone}\n❌ Invalid phone number"
        except:
            phone_result = f"📞 Phone: {phone}\n❌ Could not parse number"

    # 2. Location verification using Nominatim (OpenStreetMap)
    location = data.get('location')
    if location:
        try:
            geo_url = f'https://nominatim.openstreetmap.org/search?q={location}&format=json'
            response = requests.get(geo_url, headers={'User-Agent': 'RealTimeChecker'})
            result = response.json()
            if result:
                display_name = result[0].get('display_name')
                location_result = f"📍 Address: {location}\n✅ Location exists: {display_name}"
            else:
                location_result = f"📍 Address: {location}\n❌ Error: Claimed location might be fake"
        except:
            location_result = f"📍 Address: {location}\n❌ Error checking location"

    # 3. Website trust check
    website = data.get('website')
    if website:
        try:
            if not website.startswith('http'):
                website = 'http://' + website
            resp = requests.get(website, timeout=5)
            if resp.status_code == 200:
                website_result = f"🌐 Website: {website}\n✅ Website is reachable"
            else:
                website_result = f"🌐 Website: {website}\n⚠️ Website responded with status code {resp.status_code}"
        except:
            website_result = f"🌐 Website: {website}\n❌ Website is unreachable or possibly fake"

    return jsonify({
        'phone_result': phone_result,
        'location_result': location_result,
        'website_result': website_result
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')





