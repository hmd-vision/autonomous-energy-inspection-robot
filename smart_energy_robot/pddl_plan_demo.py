import os
import subprocess

from ament_index_python.packages import get_package_share_directory


def main():
    """
    Run the PDDL planner demonstration.

    This script is used to show that the PDDL domain and problem can generate
    a valid priority plan for the smart energy task.
    """
    package_share = get_package_share_directory("smart_energy_robot")

    # Get the installed paths for the PDDL domain and problem files.
    domain_file = os.path.join(package_share, "pddl", "smart_energy_domain.pddl")
    problem_file = os.path.join(package_share, "pddl", "smart_energy_problem.pddl")

    print("===== PDDL PLANNING DEMONSTRATION =====")
    print(f"Domain:  {domain_file}")
    print(f"Problem: {problem_file}")
    print()

    # Run pyperplan using a heuristic and greedy best-first search.
    # This is enough for this small assignment planning problem.
    command = [
        "pyperplan",
        "-H", "hff",
        "-s", "gbf",
        domain_file,
        problem_file,
    ]

    result = subprocess.run(
        command,
        text=True,
        capture_output=True,
    )

    print("Planner output:")
    print(result.stdout)

    # Some warnings may appear depending on the pyperplan installation.
    # They are printed here to make debugging easier.
    if result.stderr:
        print("Planner warnings/errors:")
        print(result.stderr)

    # Pyperplan writes the final plan to a .soln file next to the problem file.
    solution_file = problem_file + ".soln"

    if os.path.exists(solution_file):
        print("\nGenerated plan:")
        with open(solution_file, "r") as file:
            print(file.read())
    else:
        print("\nNo solution file was generated.")

    print("=======================================")


if __name__ == "__main__":
    main()
