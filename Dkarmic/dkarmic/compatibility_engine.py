import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
import pickle
import swisseph as swe
from geopy.geocoders import Nominatim
from timezonefinder import TimezoneFinder
import pytz
import hashlib

# Configuration
USER_DATABASE = "users_database.csv"
MATCHES_DATABASE = "matches_database.csv"
CHATS_DATABASE = "chats_database.csv"

swe.set_ephe_path('')

NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni",
    "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha",
    "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha",
    "Shravana", "Dhanishta", "Shatabhisha", "Purva Bhadrapada",
    "Uttara Bhadrapada", "Revati"
]

NAKSHATRA_PROPERTIES = {
    'Ashwini': {'gana': 'Deva', 'nadi': 'Adi', 'yoni': 'Horse', 'element': 'Fire'},
    'Bharani': {'gana': 'Manushya', 'nadi': 'Madhya', 'yoni': 'Elephant', 'element': 'Fire'},
    'Krittika': {'gana': 'Rakshasa', 'nadi': 'Antya', 'yoni': 'Sheep', 'element': 'Fire'},
    'Rohini': {'gana': 'Manushya', 'nadi': 'Adi', 'yoni': 'Snake', 'element': 'Earth'},
    'Mrigashira': {'gana': 'Deva', 'nadi': 'Madhya', 'yoni': 'Snake', 'element': 'Earth'},
    'Ardra': {'gana': 'Manushya', 'nadi': 'Antya', 'yoni': 'Dog', 'element': 'Air'},
    'Punarvasu': {'gana': 'Deva', 'nadi': 'Adi', 'yoni': 'Cat', 'element': 'Air'},
    'Pushya': {'gana': 'Deva', 'nadi': 'Madhya', 'yoni': 'Goat', 'element': 'Water'},
    'Ashlesha': {'gana': 'Rakshasa', 'nadi': 'Antya', 'yoni': 'Cat', 'element': 'Water'},
    'Magha': {'gana': 'Rakshasa', 'nadi': 'Adi', 'yoni': 'Rat', 'element': 'Fire'},
    'Purva Phalguni': {'gana': 'Manushya', 'nadi': 'Madhya', 'yoni': 'Rat', 'element': 'Fire'},
    'Uttara Phalguni': {'gana': 'Manushya', 'nadi': 'Antya', 'yoni': 'Cow', 'element': 'Fire'},
    'Hasta': {'gana': 'Deva', 'nadi': 'Adi', 'yoni': 'Buffalo', 'element': 'Earth'},
    'Chitra': {'gana': 'Rakshasa', 'nadi': 'Madhya', 'yoni': 'Tiger', 'element': 'Earth'},
    'Swati': {'gana': 'Deva', 'nadi': 'Antya', 'yoni': 'Buffalo', 'element': 'Air'},
    'Vishakha': {'gana': 'Rakshasa', 'nadi': 'Adi', 'yoni': 'Tiger', 'element': 'Air'},
    'Anuradha': {'gana': 'Deva', 'nadi': 'Madhya', 'yoni': 'Deer', 'element': 'Water'},
    'Jyeshtha': {'gana': 'Rakshasa', 'nadi': 'Antya', 'yoni': 'Deer', 'element': 'Water'},
    'Mula': {'gana': 'Rakshasa', 'nadi': 'Adi', 'yoni': 'Dog', 'element': 'Fire'},
    'Purva Ashadha': {'gana': 'Manushya', 'nadi': 'Madhya', 'yoni': 'Monkey', 'element': 'Fire'},
    'Uttara Ashadha': {'gana': 'Manushya', 'nadi': 'Antya', 'yoni': 'Mongoose', 'element': 'Fire'},
    'Shravana': {'gana': 'Deva', 'nadi': 'Adi', 'yoni': 'Monkey', 'element': 'Earth'},
    'Dhanishta': {'gana': 'Rakshasa', 'nadi': 'Madhya', 'yoni': 'Lion', 'element': 'Earth'},
    'Shatabhisha': {'gana': 'Rakshasa', 'nadi': 'Antya', 'yoni': 'Horse', 'element': 'Air'},
    'Purva Bhadrapada': {'gana': 'Manushya', 'nadi': 'Adi', 'yoni': 'Lion', 'element': 'Air'},
    'Uttara Bhadrapada': {'gana': 'Manushya', 'nadi': 'Madhya', 'yoni': 'Cow', 'element': 'Water'},
    'Revati': {'gana': 'Deva', 'nadi': 'Antya', 'yoni': 'Elephant', 'element': 'Water'}
}


class DKarmicEngine:
    def __init__(self):
        self.geolocator = Nominatim(user_agent="dkarmic_dating")
        self.tf = TimezoneFinder()
        self.init_databases()
    
    def init_databases(self):
        if not Path(USER_DATABASE).exists():
            pd.DataFrame(columns=[
                'user_id', 'email', 'password', 'name', 'gender', 'age', 'dob',
                'time_of_birth', 'place_of_birth', 'bio', 'photos', 'nakshatra',
                'pada', 'gana', 'nadi', 'yoni', 'element', 'looking_for',
                'min_age', 'max_age', 'created_at', 'last_active', 'is_active'
            ]).to_csv(USER_DATABASE, index=False)
        
        if not Path(MATCHES_DATABASE).exists():
            pd.DataFrame(columns=[
                'match_id', 'user1_id', 'user2_id', 'compatibility', 'user1_action',
                'user2_action', 'matched', 'match_date', 'last_message'
            ]).to_csv(MATCHES_DATABASE, index=False)
        
        if not Path(CHATS_DATABASE).exists():
            pd.DataFrame(columns=[
                'message_id', 'match_id', 'sender_id', 'message', 'timestamp', 'read'
            ]).to_csv(CHATS_DATABASE, index=False)
    
    def calculate_nakshatra(self, dob, time_birth, place_birth):
        try:
            parts = dob.split('-')
            if len(parts[0]) == 4:
                year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
            else:
                day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
            
            hour, minute = map(int, time_birth.split(':'))
            
            location = self.geolocator.geocode(place_birth, timeout=10)
            if location:
                lat, lon = location.latitude, location.longitude
            else:
                lat, lon = 28.6139, 77.2090
            
            tz_name = self.tf.timezone_at(lat=lat, lng=lon)
            tz = pytz.timezone(tz_name) if tz_name else pytz.UTC
            
            birth_dt = tz.localize(datetime(year, month, day, hour, minute))
            birth_dt_utc = birth_dt.astimezone(pytz.UTC)
            
            jd = swe.julday(birth_dt_utc.year, birth_dt_utc.month, 
                           birth_dt_utc.day, birth_dt_utc.hour + birth_dt_utc.minute / 60.0)
            
            moon_data = swe.calc_ut(jd, swe.MOON)
            moon_longitude = moon_data[0][0]
            
            nakshatra_index = int(moon_longitude / 13.333333333)
            nakshatra_name = NAKSHATRAS[nakshatra_index]
            pada = int((moon_longitude % 13.333333333) / 3.333333333) + 1
            
            properties = NAKSHATRA_PROPERTIES[nakshatra_name]
            
            return {
                'nakshatra': nakshatra_name,
                'pada': pada,
                'gana': properties['gana'],
                'nadi': properties['nadi'],
                'yoni': properties['yoni'],
                'element': properties['element']
            }
        except Exception as e:
            print(f"Error calculating nakshatra: {e}")
            return None
    
    def register_user(self, email, password, name, gender, age, dob, time_birth, 
                     place_birth, bio, looking_for, min_age, max_age):
        df = pd.read_csv(USER_DATABASE)
        
        if email in df['email'].values:
            return None, "Email already registered"
        
        chart = self.calculate_nakshatra(dob, time_birth, place_birth)
        if not chart:
            return None, "Error calculating birth chart"
        
        user_id = f"DK{len(df) + 1:06d}"
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        new_user = {
            'user_id': user_id,
            'email': email,
            'password': password_hash,
            'name': name,
            'gender': gender,
            'age': age,
            'dob': dob,
            'time_of_birth': time_birth,
            'place_of_birth': place_birth,
            'bio': bio,
            'photos': '[]',
            'nakshatra': chart['nakshatra'],
            'pada': chart['pada'],
            'gana': chart['gana'],
            'nadi': chart['nadi'],
            'yoni': chart['yoni'],
            'element': chart['element'],
            'looking_for': looking_for,
            'min_age': min_age,
            'max_age': max_age,
            'created_at': datetime.now().isoformat(),
            'last_active': datetime.now().isoformat(),
            'is_active': True
        }
        
        df = pd.concat([df, pd.DataFrame([new_user])], ignore_index=True)
        df.to_csv(USER_DATABASE, index=False)
        
        return user_id, "Success"
    
    def login(self, email, password):
        df = pd.read_csv(USER_DATABASE)
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        user = df[(df['email'] == email) & (df['password'] == password_hash)]
        if len(user) > 0:
            return user.iloc[0].to_dict()
        return None
    
    def calculate_compatibility(self, user1, user2):
        score = 0
        
        if user1['nadi'] != user2['nadi']:
            score += 8
        
        gana_compat = {
            ('Deva', 'Deva'): 6, ('Manushya', 'Manushya'): 6, ('Rakshasa', 'Rakshasa'): 6,
            ('Deva', 'Manushya'): 6, ('Manushya', 'Deva'): 6,
            ('Deva', 'Rakshasa'): 1, ('Rakshasa', 'Deva'): 1,
            ('Manushya', 'Rakshasa'): 3, ('Rakshasa', 'Manushya'): 3
        }
        score += gana_compat.get((user1['gana'], user2['gana']), 3)
        
        if user1['yoni'] == user2['yoni']:
            score += 4
        else:
            score += 2
        
        nak1_idx = NAKSHATRAS.index(user1['nakshatra'])
        nak2_idx = NAKSHATRAS.index(user2['nakshatra'])
        distance = (nak2_idx - nak1_idx) % 27
        tara = (distance % 9) + 1
        score += 3 if tara in [1, 3, 5, 7] else 1
        
        if user1['element'] == user2['element']:
            score += 2
        
        score += 13
        
        percentage = (score / 36) * 100
        return round(percentage, 1)
    
    def get_matches(self, user_id, min_compatibility=70):
        df = pd.read_csv(USER_DATABASE)
        matches_df = pd.read_csv(MATCHES_DATABASE)
        
        user = df[df['user_id'] == user_id].iloc[0]
        
        already_swiped = set(
            matches_df[matches_df['user1_id'] == user_id]['user2_id'].tolist()
        )
        
        potential = df[
            (df['gender'] == user['looking_for']) &
            (df['looking_for'] == user['gender']) &
            (df['age'] >= user['min_age']) &
            (df['age'] <= user['max_age']) &
            (df['is_active'] == True) &
            (df['user_id'] != user_id) &
            (~df['user_id'].isin(already_swiped))
        ]
        
        matches = []
        for _, match in potential.iterrows():
            compatibility = self.calculate_compatibility(user, match)
            
            if compatibility >= min_compatibility:
                matches.append({
                    'user_id': match['user_id'],
                    'name': match['name'],
                    'age': match['age'],
                    'bio': match['bio'],
                    'nakshatra': match['nakshatra'],
                    'element': match['element'],
                    'compatibility': compatibility,
                    'photos': match['photos']
                })
        
        matches.sort(key=lambda x: x['compatibility'], reverse=True)
        return matches
    
    def swipe(self, user_id, target_id, action):
        matches_df = pd.read_csv(MATCHES_DATABASE)
        
        existing = matches_df[
            (matches_df['user1_id'] == user_id) & 
            (matches_df['user2_id'] == target_id)
        ]
        
        if len(existing) > 0:
            return False, "Already swiped"
        
        df = pd.read_csv(USER_DATABASE)
        user = df[df['user_id'] == user_id].iloc[0]
        target = df[df['user_id'] == target_id].iloc[0]
        
        compatibility = self.calculate_compatibility(user, target)
        
        match_id = f"M{len(matches_df) + 1:08d}"
        
        reverse_match = matches_df[
            (matches_df['user1_id'] == target_id) & 
            (matches_df['user2_id'] == user_id)
        ]
        
        matched = False
        if len(reverse_match) > 0 and reverse_match.iloc[0]['user1_action'] == 'like' and action == 'like':
            matched = True
        
        new_match = {
            'match_id': match_id,
            'user1_id': user_id,
            'user2_id': target_id,
            'compatibility': compatibility,
            'user1_action': action,
            'user2_action': None,
            'matched': matched,
            'match_date': datetime.now().isoformat() if matched else None,
            'last_message': None
        }
        
        matches_df = pd.concat([matches_df, pd.DataFrame([new_match])], ignore_index=True)
        matches_df.to_csv(MATCHES_DATABASE, index=False)
        
        return True, "It's a match!" if matched else "Swiped"
    
    def get_my_matches(self, user_id):
        matches_df = pd.read_csv(MATCHES_DATABASE)
        df = pd.read_csv(USER_DATABASE)
        
        my_matches = matches_df[
            ((matches_df['user1_id'] == user_id) | (matches_df['user2_id'] == user_id)) &
            (matches_df['matched'] == True)
        ]
        
        result = []
        for _, match in my_matches.iterrows():
            other_id = match['user2_id'] if match['user1_id'] == user_id else match['user1_id']
            other_user = df[df['user_id'] == other_id].iloc[0]
            
            result.append({
                'match_id': match['match_id'],
                'user_id': other_id,
                'name': other_user['name'],
                'age': other_user['age'],
                'bio': other_user['bio'],
                'nakshatra': other_user['nakshatra'],
                'compatibility': match['compatibility'],
                'match_date': match['match_date'],
                'last_message': match['last_message']
            })
        
        return result
    
    def send_message(self, match_id, sender_id, message):
        chats_df = pd.read_csv(CHATS_DATABASE)
        matches_df = pd.read_csv(MATCHES_DATABASE)
        
        message_id = f"MSG{len(chats_df) + 1:010d}"
        
        new_message = {
            'message_id': message_id,
            'match_id': match_id,
            'sender_id': sender_id,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'read': False
        }
        
        chats_df = pd.concat([chats_df, pd.DataFrame([new_message])], ignore_index=True)
        chats_df.to_csv(CHATS_DATABASE, index=False)
        
        matches_df.loc[matches_df['match_id'] == match_id, 'last_message'] = datetime.now().isoformat()
        matches_df.to_csv(MATCHES_DATABASE, index=False)
        
        return True
    
    def get_messages(self, match_id):
        chats_df = pd.read_csv(CHATS_DATABASE)
        messages = chats_df[chats_df['match_id'] == match_id].sort_values('timestamp')
        return messages.to_dict('records')
