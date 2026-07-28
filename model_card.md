# Model Card: PawPal+ Agentic Planner

## System Overview
PawPal+ is an application that helps pet owners organize and schedule daily care tasks such as feeding, walking, grooming, and medication. The PlannerAgent makes the system more reliable by creating a daily plan, checking it for scheduling conflicts, correcting detected problems, and reporting a confidence score for the final plan.

## Limitations and Biases
 One limitation of PawPal+ is that it only works with the information provided by the user. If the information is incomplete or incorrect, the system could create an inaccurate schedule. Its recommendations may also be biased toward general pet-care routines because every animal has different needs based on its species, age, breed, and health. The system should assist with organization, but it cannot replace advice from a veterinarian. 

## Potential Misuse and Prevention
 PawPal+ could be misused if someone treats its recommendations as professional veterinary advice or depends on it during an emergency. A person could also enter incorrect medication information and follow the resulting schedule without confirming it. To reduce these risks, I would limit the system to planning and reminders, validate the information entered, display safety warnings, and direct users to a veterinarian for medical decisions or emergencies. 

## Testing Surprises
 What surprised me during testing was how a small mistake, such as pasting code into the wrong file tab, could break the entire import and prevent the program from running. This showed me that small details matter when building and testing a system. I was also surprised that the confidence score behaved as designed, which helped confirm that the system’s logic was working correctly. 

## AI Collaboration
I used AI as a coach throughout this project. It helped me design the agent, understand Python concepts, debug errors, and review my work. I made the final decisions and verified the code and results myself. 

### A helpful AI suggestion
One helpful AI suggestion was creating a plan, check, and fix workflow together with a confidence score. This made the system more reliable because it could evaluate its plan and correct problems. The AI also helped me quickly identify that I had pasted code into the wrong file after analyzing a single error message.

### A flawed AI suggestion
 One flawed AI suggestion happened when the AI provided a code example that accidentally included a duplicate plan_day method and misplaced arrow notes. After I pasted it, VS Code showed a “code is structurally unreachable” error. The AI also initially began completing parts of the assignment for me instead of guiding me. I corrected its approach and asked it to explain each step so I could understand and complete the work myself. 
