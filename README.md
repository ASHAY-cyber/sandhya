# Sandhya

Student entry for the Schneider Electric / Yuva Yodha Energy Tech Hackathon 2026, Challenge 03: grid reliability and renewable intermittency.

Sandhya is a controller for one 11 kV city line. On short evenings it moves the load of water pumps, cooling and battery-swap hubs, and uses one battery, so that fewer homes are switched off.

**These are simulation results. Nothing has been installed on a real line.** The shortages, equipment and driver behaviour are assumed. Home demand comes from small groups of metered homes in Bareilly and Mathura, scaled up to 4,800 homes. On 123 of the 142 evenings in the main result, one record from about 27 homes stands in for every line.

## Try it
1. Download `demo.html` and open it in a browser. It works offline.
2. Run the demo check, which needs only Python 3:
   `python3 code/quick_check.py`
3. Run the controller on one shortage evening, which needs a C++17 compiler:
   `cd code && c++ -std=c++17 -I controller controller_check.cpp -o check && ./check`

[code/README.md](code/README.md) links each claim to its script and output, and lists the failed tests and what is not included.
