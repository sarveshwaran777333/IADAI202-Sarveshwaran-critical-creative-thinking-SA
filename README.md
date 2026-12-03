## IADAI202-Sarveshwaran-critical---creative-thinking-SA

# 🌿 Digital GreenWall
A Gamified Eco-Interaction Companion App Prototype

Digital GreenWall is an interactive, high-fidelity web prototype that helps school and college students reconnect with nature through daily eco-actions, a growing 3D avatar, team missions and rewards.

The app is built with Python (standard library), HTML, CSS, JavaScript and Three.js. A single app.py file runs a small web server and serves the whole interface, so it can be started with one command.

This project was created for the assignment "From Empathy to Execution: Designing User-Centered AI Digital Solutions Prototype" (Scenario 1) in Critical and Creative Thinking.

# 📌 Project Overview

Many urban young people spend most of their day on screens and have few daily moments in nature. GreenBloom Tech Pvt. Ltd. wants to change this with a companion app that makes small environmental actions fun, social and habit-forming.

Digital GreenWall turns real-world actions (watering a plant, spotting a bird, skipping plastic) into growth for a living 3D tree avatar. The more a student acts, the more their avatar grows, from a seedling to a full canopy.

The app provides:

Daily eco-challenges with easy, medium and hard levels
Proof submission through photo selection
A 3D avatar that evolves with eco-points
A progress dashboard with points, avatar health and CO2 impact
A simulated AR garden
A weekly team mission and a leaderboard
Badges, avatar accessories and an eco-discount reward
An educational eco-fact on the home screen
Pop-up notifications for feedback and level-ups

# 🎯 Project Objective

The main objective is to design and build a youth-friendly prototype that encourages real-world environmental action through gamification.

The project focuses on:

Understanding why young people feel disconnected from nature.
Defining a clear user problem and personas.
Turning eco-actions into a growth metaphor (seedling to canopy).
Designing clear user flows from home screen to challenge, proof and reward.
Building an engaging, accessible, nature-inspired interface.
Testing with peers and improving the design from their feedback.
Documenting the process in a professional, open-source way.

# 🧭 Design Thinking Process

Stage	What was done
1. Empathize and Define	Survey of eco-habits and screen time, empathy map, personas, mood board, early avatar growth sketches
2. Ideate and Sketch	SCAMPER and "How Might We" brainstorming, wireframes, user flows, challenge levels, proof and reward flow
3. Prototype and Build	Figma mockups and this working web prototype (app.py) with all five compulsory features
4. Test, Reflect and Iterate	Peer testing, structured feedback form, ethical reflection, design changes
5. Develop and Showcase	Final prototype, GitHub repository and this README

📎 Add your own artefacts to the repository, for example /research, /wireframes and /testing folders, and link them here.

# 🔬 Main Research Findings

Replace this section with findings from your own survey and reading. Suggested structure:

Survey results: how many respondents, their average screen time and how often they spend time outdoors. (add numbers)
Pain points: for example "I forget," "it feels pointless alone," "I don't know what to do."
What motivates users: friends, visible progress, rewards, fun.
Design decisions this led to: daily short tasks, team missions, an avatar that grows, and encouraging messages instead of rank-only leaderboards.

# 👤 Personas and Empathy Map

Add images or links here.

Persona 1: (name, age, goals, frustrations)
Persona 2: (name, age, goals, frustrations)
Empathy map: (image link)
Mood board: (image link)

# ✨ Key Features

1. Daily Eco-Challenges

Six tasks across three levels. Each completed task gives points and keeps the streak going.

Challenge	Level	Points
Water a plant	Easy	10
Spot a bird	Easy	10
No plastic for a day	Medium	25
Recycled bottle planter	Medium	30
Walk or cycle to class	Hard	45
Compost a week of scraps	Hard	60

Users tap Add proof, choose a photo, and the task is marked done and points are added.

2. AR Nature Simulation

A simulated AR garden shows a virtual plant growing on a desk. Its size and shape change as the avatar's stage changes. This is a storyboard-style simulation, not real AR.

3. User Progress Dashboard
Eco-points with a progress bar
Avatar health (starts at 40% and rises with points)
Impact shown as estimated CO2 avoided
4. Team Missions and Leaderboard

A weekly team mission bar fills as the user earns points. The leaderboard re-sorts live. A supportive message is shown instead of rank alone, to reduce competition anxiety.

5. Rewards and Recognition

Six unlockable badges, a cycle of avatar accessories (flower colours) and an eco-discount message that appears as users progress.

Avatar Evolution
Eco-points	Avatar stage
0 to 19	Seedling
20 to 49	Sprout
50 to 99	Sapling
100 to 149	Young tree
150+	Full canopy

# 🗺️ App Flow and Navigation Logic

Home  →  Daily Challenges  →  Add proof  →  Points + avatar growth
  │                                               │
  ├──→ Dashboard (points, health, impact) ←───────┤
  ├──→ AR Garden (virtual plant, water it)        │
  ├──→ Team Mission + Leaderboard ←───────────────┤
  └──→ Rewards (badges, accessories, discount) ←──┘

A fixed top navigation bar lets users jump to any section at any time. The 3D avatar stays visible in the background so growth is always seen.

# 🎨 Design Choices

Nature-inspired palette: deep forest green, lichen green, sky blue, clay brown and a blossom pink accent.
Typography: Bricolage Grotesque for the interface and Fraunces Italic for the brand name.
Motion with purpose: the avatar grows, particles celebrate level-ups, cards tilt on hover and bars fill smoothly.
Accessibility: keyboard focus styles, live-region notifications, an aria-hidden decorative canvas, a responsive layout and a reduced-motion setting that switches animations off.
Ethics and wellbeing: no punishment for missed days, encouraging team messages, and no personal data collected.

# 🛠️ Technologies Used

Area	Tool
Backend and server	Python 3 standard library (http.server)
Interface	HTML5, CSS3, JavaScript
3D graphics	Three.js (r128, loaded from a CDN)
Fonts	Google Fonts
Design and prototyping	Figma / Canva
Documentation and hosting	GitHub

# 📦 Project Structure

IADAI 203-[StudentID]-[StudentName]/
│
├── app.py            # Server + full front-end (HTML, CSS, JS, Three.js)
└── README.md          # Sketches and Figma exports
⚙️ Installation and Running

No packages need to be installed. You need Python 3.8 or newer and an internet connection (for Three.js and fonts).

bash
git clone https://github.com/<your-username>/<your-repository>.git
cd <your-repository>
python app.py

Then open http://localhost:8000 in your browser.

API (used by the front end)
Method	Route	Purpose
GET	/	Serves the web app
GET	/api/data	Returns challenges, teams, current state and an eco-fact
POST	/api/complete	Marks a challenge complete and adds its points
🖼️ Screenshots

Add your screenshots to the screenshots/ folder and update the file names below.

Screen	Image
Home with 3D avatar	![Home](screenshots/home.png)
Daily challenges	![Challenges](screenshots/challenges.png)
Dashboard	![Dashboard](screenshots/dashboard.png)
AR garden	![AR](screenshots/ar.png)
Team and leaderboard	![Teams](screenshots/teams.png)
Rewards	![Rewards](screenshots/rewards.png)
🎬 Figma Prototype

🔗 Figma prototype link: (paste your link here)

🔬 Testing and Iteration

Fill this in with your real results. Do not include findings you did not collect.

Testers: (for example, 3 classmates)
Method: observation and a Google Forms feedback survey
What worked: (for example, avatar growth was motivating)
What did not work: (for example, confusion about proof upload)
Iteration 1: (change made, with before and after screenshots)
Iteration 2: (change made, with before and after screenshots)
Ethical Reflection
Fairness: challenges should be possible for users with limited outdoor access, so indoor options are included.
Accessibility: colour is not the only way progress is shown, and motion can be reduced.
Privacy: proof photos should be stored only with consent and never shared publicly without permission.
Wellbeing: leaderboards can cause anxiety, so supportive messages are shown beside ranks.
📚 References
The Nature Conservancy, Youth Engagement Annual Impact Report (2016): https://www.nature.org/media/aboutus/youth-engagement-annual-impact-report-2016.pdf
UNEP, Youth, Education and Environment: https://www.unep.org/topics/youth-education-and-environment
Yu-kai Chou, Octalysis Gamification Framework: https://yukaichou.com/gamification-examples/octalysis-complete-gamification-framework/
Nielsen Norman Group, User-Centered Design: https://www.nngroup.com/topic/user-centered-design/
Interaction Design Foundation, User-Centered Design: https://www.interaction-design.org/literature/topics/user-centered-design
Research article (ScienceDirect): https://www.sciencedirect.com/science/article/abs/pii/S0747563224003972
Research article (ScienceDirect): https://www.sciencedirect.com/science/article/pii/S2590291123001377
Research article (Springer): https://link.springer.com/article/10.1007/s10956-025-10218-z

Add any further sources you actually used.

⚠️ Limitations
Prototype only: progress is stored in the server's memory and resets when the server restarts.
Simulated AR: the AR garden is an illustration, not real camera-based AR.
Proof upload: the chosen photo is not stored or checked; selecting one marks the task complete.
Static teams: the other teams on the leaderboard use fixed scores.
Fixed streak: the streak value is a placeholder and does not yet track real days.
Estimated impact: the CO2 figure is a simple guide (0.12 kg per point), not a scientific measurement.
Single user: there are no accounts or logins.
Internet needed: Three.js and fonts load from a CDN.
🚀 Future Improvements
Real AR using WebXR
Saved progress with a database and user accounts
Photo verification and a moderation flow
Real daily streak tracking and reminders
Live team missions with real friends and classmates
Bird and plant recognition using AI
More avatar types and accessories
School and college leaderboards with privacy controls
Multilingual support
📌 Conclusion

Digital GreenWall shows how human-centred design, gamification and 3D visuals can make small environmental actions feel rewarding. By linking real-world actions to a growing avatar, the prototype aims to build lasting, enjoyable nature habits among young people.

👨‍💻 Credits
Name: (your full name)
Candidate Registration Number: (your number)
CRS: Artificial Intelligence
Course: Critical and Creative Thinking
School: (your school name)
Mentor: (your mentor's name)
