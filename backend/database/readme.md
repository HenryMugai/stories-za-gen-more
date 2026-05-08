KIBAO/
│
├── backend/                          # Flask lives here
│   ├── app.py                        # App factory
│   ├── config.py                     # Dev/Prod config
│   ├── run.py                        # python run.py to start
│   ├── requirements.txt
│   ├── .env                          # DB creds, secret key
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── main.py                   # index, home routes
│   │   ├── engagement.py             # /scan, /submit, /result
│   │   ├── admin.py                  # /admin/* routes
│   │   └── api.py                    # /api/* JSON endpoints
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── submission.py             # Stores full user submission
│   │   ├── scan.py                   # QR scan tracking
│   │   ├── story.py                  # Gen-Z story text
│   │   └── photo.py                  # Photo file reference
│   │
│   ├── services/
│   │   ├── upload_service.py         # Handles photo saving
│   │   └── card_service.py           # Story card generation
│   │
│   └── database/
│       └── schema.sql                # The schema I gave you
│
├── frontend/
│   ├── assets/
│   │   ├── css/
│   │   │   ├── base.css              # Resets, root variables
│   │   │   ├── style.css             # Global / shared styles
│   │   │   ├── animations.css        # GSAP + keyframes
│   │   │   ├── components.css        # Buttons, cards, tags
│   │   │   ├── layout.css            # Grid, flex, wrappers
│   │   │   ├── responsive.css        # Mobile breakpoints
│   │   │   ├── index.css             # Landing page only
│   │   │   ├── experience.css        # 4-step flow styles
│   │   │   ├── result.css            # Poster + result page
│   │   │   └── admin.css             # Admin dashboard
│   │   │
│   │   ├── js/
│   │   │   ├── main.js               # Landing page logic
│   │   │   ├── experience.js         # Step flow controller
│   │   │   ├── camera.js             # getUserMedia, capture
│   │   │   ├── card-generator.js     # Canvas card builder
│   │   │   ├── result.js             # Result page logic
│   │   │   ├── share.js              # Web Share API
│   │   │   ├── analytics.js          # Event tracking → Flask API
│   │   │   ├── api.js                # All fetch() calls to Flask
│   │   │   └── utils.js              # Shared helpers
│   │   │
│   │   ├── images/
│   │   │   ├── Kibao Gin Logo.png
│   │   │   ├── Kibao Logo.pdf.png
│   │   │   └── images.webp
│   │   │
│   │   └── fonts/
│   │
│   ├── vendor/
│   │   └── gsap.min.js
│   │
│   ├── admin/
│   │   ├── index.html                # Admin dashboard
│   │   ├── submissions.html          # View all stories + photos
│   │   └── analytics.html            # Scans, completions, drop-offs
│   │
│   ├── index.html                    # Landing / QR destination ✅
│   ├── experience.html               # The 4-step journey ✅
│   └── result.html                   # Story card + share ✅
│
├── uploads/                          # Flask saves photos here
│   ├── photos/
│   └── cards/
│
├── .env.example
├── .gitignore
└── README.md