# Replace the entry_points block inside setup() in fourth/setup.py with this.
# (The topics/ and tf/ folders add more lines to this same list.)

entry_points={
    'console_scripts': [
        'server = fourth.server:main',
        'client = fourth.client:main',
        'spawn = fourth.spawn:main',
    ],
},
