from compatibility_engine import DKarmicEngine

engine = DKarmicEngine()

# Create demo users
demo_users = [
    {
        'email': 'raj@demo.com',
        'password': 'demo123',
        'name': 'Raj Sharma',
        'gender': 'Male',
        'age': 28,
        'dob': '1996-08-15',
        'time_of_birth': '06:30',
        'place_of_birth': 'Delhi, India',
        'bio': 'Software Engineer | Love trekking',
        'looking_for': 'Female',
        'min_age': 24,
        'max_age': 32
    },
    {
        'email': 'priya@demo.com',
        'password': 'demo123',
        'name': 'Priya Singh',
        'gender': 'Female',
        'age': 26,
        'dob': '1998-03-22',
        'time_of_birth': '14:20',
        'place_of_birth': 'Mumbai, India',
        'bio': 'Artist & Yoga Enthusiast',
        'looking_for': 'Male',
        'min_age': 25,
        'max_age': 35
    },
    {
        'email': 'ananya@demo.com',
        'password': 'demo123',
        'name': 'Ananya Patel',
        'gender': 'Female',
        'age': 27,
        'dob': '1997-11-10',
        'time_of_birth': '09:15',
        'place_of_birth': 'Bangalore, India',
        'bio': 'Doctor | Foodie | Travel lover',
        'looking_for': 'Male',
        'min_age': 26,
        'max_age': 35
    }
]

for user in demo_users:
    user_id, msg = engine.register_user(**user)
    print(f"Created: {user['name']} - {user_id}")
