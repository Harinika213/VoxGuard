import subprocess
import sys


def run_step(description, command):
    print(f"\n========== {description} ==========\n", flush=True)

    result = subprocess.run(command, check=False)

    if result.returncode != 0:
        print(f"\nFAILED: {description}")
        sys.exit(result.returncode)


def main():
    print("\n========== VOXGUARD EXECUTION ==========", flush=True)

    # Step 1: Run the complete sample processing pipeline.
    run_step(
        "STEP 1: END-TO-END DEMO",
        [sys.executable, "-m", "src.demo"]
    )

    # Step 2: Evaluate policy detection.
    run_step(
        "STEP 2: POLICY EVALUATION",
        [sys.executable, "-m", "src.evaluation"]
    )

    # Step 3: Run automated invariant tests.
    run_step(
        "STEP 3: AUTOMATED TESTS",
        [sys.executable, "-m", "pytest", "-v"]
    )

    print("\n========== VOXGUARD COMPLETED SUCCESSFULLY ==========")


if __name__ == "__main__":
    main()