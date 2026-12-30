

### **🔥 GitHub Contribution Activity Simulator**

<p align="justify">
It is a Python-based command-line application designed to simulate GitHub-style contribution activity patterns using customizable personas and date ranges. It provides an interactive terminal experience with configuration options, activity planning, progress indicators, and a summary of generated activity. The project demonstrates Python automation, randomized scheduling, persona-based configuration, and terminal-based reporting through a simple and interactive interface.
</p>

<p align="center">
  <img src="Commitcraft-pro.svg" width="100%" alt="CommitCraft Pro">
</p>

> [!NOTE]
> <p align="justify">This tool is intended for **local simulation, personal and only for educational purposes**. It is designed to help you experiment with Git history and explore visualization patterns on your profile. **We are not responsible for how you use this tool or any consequences resulting from its use.** Simulated activities are not genuine GitHub contribution history. Use it responsibly!</p>
---

## **✨ Features**

- **Interactive CLI:** User-friendly terminal interface powered by Rich.
- **Multiple Personas:** Choose an activity style based on your preferred profile.
- **Custom Date Range:** Generate an activity plan for a selected period.
- **Random Activity Generation:** Generate varied activity dates and times.
- **Commit Message Categories:** Different message styles such as `feat`, `fix`, `refactor`, `docs`, `perf`, and `chore`.
- **Activity Summary:** Display total activities, active days, activity rate, and selected persona.
- **Progress Display:** Show the generation process with terminal progress indicators.
- **Local Activity Log:** Save generated entries in a simulation log.


## **👤 Available Personas**

<p align="justify"> CommitCraft Pro provides three different activity personas: Student, Professional, and Hardcore. Each persona represents a different activity pattern and controls how frequently activities are generated, which days are more active, and the time range in which activities may occur. These predefined profiles help users simulate different development routines without manually configuring every activity.</p>

```shell
🎓 Student        -   Represents a student-style development routine with flexible activity patterns, focusing on learning, practice, and project development.
💼 Professional   -   Represents a structured development routine with more consistent weekday activity and a balanced schedule.
🔥 Hardcore       -   Represents an intensive development routine with higher activity frequency and a more active contribution pattern.
```
<p align="justify">
Each persona uses its own predefined configuration, including weekday and weekend activity weights, activity frequency, probability of gaps, and preferred working hours. Based on these settings, the application generates a randomized activity plan that reflects the selected persona. Users can select a persona according to the type of activity pattern they want to simulate. This makes the application flexible and allows different activity schedules to be generated using the same tool. </p>

## **📁 Project Structure**

```text
GRAPH-GREENER-PRO/
│
├── CommitCraft_Pro.py
├── Contribution-log.txt
├── Commitcraft-pro.svg
├── LICENECE
└── README.md
```



## **📋 Requirements**

<p align="justify">
Before running CommitCraft Pro, ensure that the following software and tools are available on your system for proper execution.
</p>

- **Python 3.9 or above:** Required to execute the application and its Python-based functionality.
- **Git:** Required for repository-related operations and Git integration.
- **Internet Connection:** Required to access GitHub API services and retrieve account information.
- **Python Libraries:** Typer, Rich, and Requests are required for CLI interaction, terminal formatting, and API communication.



## **🚀 Installation**


- **Open the GitHub Repository:** Visit your private GitHub repository and open its main page.

- **Copy the Repository URL:** Click the **Code** button and copy the repository URL.

- **Clone the Repository:** Open Terminal execute the following command: <code>git clone YOUR_REPOSITORY_URL</code>

- **Open the Project Folder:** Navigate to the cloned project directory and launch Terminal inside that folder.

- **Install Dependencies:** Install required Python libraries using: <code>pip install typer requests rich python-dateutil</code>

- **Run the Application:** After installing the dependencies, execute Python file: <code>python CommitCraft_Pro.py</code>

- **configure preferences:** Once application starts, follow on-screen instructions and generate your activity simulation.




### **⭐ Support the Project**

<p align="justify">
If you find CommitCraft Pro useful, consider giving this repository a ⭐ Star on GitHub! Your support helps increase the project's visibility, encourages further improvements, and motivates continued development. Every star is appreciated!
</p>


<p align="center">
  <strong>Star ⭐ the repository and support the project!</strong>
</p>


## **📜 License**

<p align="justify">
This project is licensed under the MIT License. You are free to use, modify, and distribute the software in accordance with the license terms. For more details, see the <a href="LICENSE">LICENSE</a> file.
</p>
