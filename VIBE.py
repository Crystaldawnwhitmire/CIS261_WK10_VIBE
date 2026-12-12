import csv


#Crystal Whitmire
#CIS261
#WK10 VIBE Coding


def get_input(prompt):
    value = input(prompt)
    if value.strip().upper() in ("ESC", "\x1b"):
        print("\nExiting program.")
        raise SystemExit
    return value


def get_nonempty_input(prompt):
    """Return a non-empty value entered by the user."""
    while True:
        value = get_input(prompt).strip()
        if value:
            return value
        print("This field cannot be blank. Please try again.")


def get_test_score(test_number):
    """Return a test score between 0 and 100."""
    while True:
        try:
            score = float(get_input(f"Enter Test {test_number} score (0-100): "))
        except ValueError:
            print("Please enter a number.")
            continue

        if 0 <= score <= 100:
            return score
        print("The score must be between 0 and 100.")


def calculate_grade(average):
    """Convert an average score to a letter grade."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


class Student:
    def __init__(self, name, student_id, test_scores):
        self.name = name
        self.student_id = student_id
        self.test_scores = test_scores
        self.average = sum(test_scores) / len(test_scores)
        self.grade = calculate_grade(self.average)


def get_student_record():
    name = get_nonempty_input("Enter student name: ")
    student_id = get_nonempty_input("Enter student ID: ")
    scores = [get_test_score(test_number) for test_number in range(1, 4)]
    return Student(name, student_id, scores)


def get_yes_no_input(prompt):
    while True:
        response = get_input(prompt).strip().lower()
        if response in ("y", "n"):
            return response == "y"
        print("Please enter y or n.")


def load_pipe_delimited_records(file_contents):
    student_records = []
    rows = csv.reader(file_contents.splitlines(), delimiter="|")

    for record_number, row in enumerate(rows, start=1):
        if not row or all(not field.strip() for field in row):
            continue
        if [field.strip().lower() for field in row] == [
            "name", "id", "test1", "test2", "test3", "average", "grade"
        ]:
            continue
        if len(row) != 7:
            raise ValueError(f"Saved student record {record_number} must contain 7 pipe-delimited fields.")

        try:
            scores = [float(row[index]) for index in range(2, 5)]
        except ValueError as error:
            raise ValueError(f"Invalid test score in saved student record {record_number}.") from error

        if any(score < 0 or score > 100 for score in scores):
            raise ValueError(f"Test scores in saved student record {record_number} must be between 0 and 100.")

        student_records.append(Student(row[0], row[1], scores))

    return student_records


def load_student_records():
    try:
        with open("student_grades.txt", "r", encoding="utf-8") as input_file:
            file_contents = input_file.read()
    except FileNotFoundError:
        return []
    except (OSError, UnicodeError) as error:
        raise SystemExit(
            "Could not read 'student_grades.txt'. Check that the file is accessible. "
            f"Details: {error}"
        ) from None

    first_line = next(
        (line for line in file_contents.splitlines() if line.strip()),
        "",
    )
    if first_line:
        try:
            is_pipe_delimited = len(next(csv.reader([first_line], delimiter="|"))) == 7
            if is_pipe_delimited:
                return load_pipe_delimited_records(file_contents)
        except csv.Error as error:
            raise SystemExit(
                "Could not parse 'student_grades.txt'. Check that it uses the expected "
                f"pipe-delimited format. Details: {error}"
            ) from None

    record_blocks = []
    current_block = []
    for line in file_contents.splitlines():
        if line.strip():
            current_block.append(line)
        elif current_block:
            record_blocks.append(current_block)
            current_block = []
    if current_block:
        record_blocks.append(current_block)

    student_records = []
    for record_number, block in enumerate(record_blocks, start=1):
        if block == ["Student Records"]:
            continue

        fields = {}
        for line in block:
            label, separator, value = line.partition(":")
            if not separator:
                raise ValueError(f"Malformed saved student record {record_number}: {line}")
            fields[label.strip()] = value.strip()

        required_fields = ["Name", "Student ID", "Test 1", "Test 2", "Test 3"]
        missing_fields = [field for field in required_fields if field not in fields]
        if missing_fields:
            missing = ", ".join(missing_fields)
            raise ValueError(f"Saved student record {record_number} is missing: {missing}")

        try:
            scores = [float(fields[f"Test {test_number}"]) for test_number in range(1, 4)]
        except ValueError as error:
            raise ValueError(f"Invalid test score in saved student record {record_number}.") from error

        if any(score < 0 or score > 100 for score in scores):
            raise ValueError(f"Test scores in saved student record {record_number} must be between 0 and 100.")

        student_records.append(Student(fields["Name"], fields["Student ID"], scores))

    return student_records


def search_student_records(student_records):
    if not get_yes_no_input("Search for a student by name? (y/n): "):
        return

    search_name = get_input("Enter the exact student name (case-sensitive): ").strip()
    matches = [student for student in student_records if student.name == search_name]
    if not matches:
        print(f"No student found with the exact name '{search_name}'.")
        return

    print(f"\nMatching student records for '{search_name}'")
    for student in matches:
        print(f"\nName: {student.name}")
        print(f"Student ID: {student.student_id}")
        for test_number, score in enumerate(student.test_scores, start=1):
            print(f"Test {test_number}: {score:.2f}")
        print(f"Average: {student.average:.2f}")
        print(f"Letter Grade: {student.grade}")


def save_student_records(student_records):
    try:
        with open("student_grades.txt", "w", encoding="utf-8") as output_file:
            writer = csv.writer(output_file, delimiter="|", lineterminator="\n")
            writer.writerow(["name", "id", "test1", "test2", "test3", "average", "grade"])
            for student in student_records:
                writer.writerow([
                    student.name,
                    student.student_id,
                    *(f"{score:.2f}" for score in student.test_scores),
                    f"{student.average:.2f}",
                    student.grade,
                ])
    except (OSError, csv.Error) as error:
        raise SystemExit(
            "Could not save records to 'student_grades.txt'. Check folder permissions "
            f"and available disk space. Details: {error}"
        ) from None
    print(f"Saved {len(student_records)} student record(s) to 'student_grades.txt'.")


def main():
    print("Student Grade Calculator")
    print("Press Esc then Enter, or type ESC, at any prompt to exit.")
    try:
        student_records = load_student_records()
    except ValueError as error:
        raise SystemExit(
            "Could not load records from 'student_grades.txt'. Check the saved values "
            f"and file format. Details: {error}"
        ) from None

    if student_records:
        print(f"Loaded {len(student_records)} saved student record(s) from 'student_grades.txt'.")
    else:
        print("No saved student records found. Add a student to create 'student_grades.txt'.")

    while True:
        prompt = (
            "Add another student record? (y/n): "
            if student_records
            else "Add a student record? (y/n): "
        )
        if not get_yes_no_input(prompt):
            break
        print(f"\nEnter student record {len(student_records) + 1}")
        student_records.append(get_student_record())
        save_student_records(student_records)

    if not student_records:
        print("\nNo student records to display.")
        return

    headers = ["Name", "Student ID", "Test 1", "Test 2", "Test 3", "Average", "Grade"]
    rows = [
        [
            student.name,
            student.student_id,
            *(f"{score:.2f}" for score in student.test_scores),
            f"{student.average:.2f}",
            student.grade,
        ]
        for student in student_records
    ]
    widths = [
        max(len(header), *(len(row[index]) for row in rows))
        for index, header in enumerate(headers)
    ]
    separator = "+" + "+".join("-" * (width + 2) for width in widths) + "+"

    print("\nStudent Records")
    print(separator)
    print("| " + " | ".join(header.ljust(width) for header, width in zip(headers, widths)) + " |")
    print(separator)
    for row in rows:
        cells = [
            value.rjust(width) if 2 <= index <= 5 else value.ljust(width)
            for index, (value, width) in enumerate(zip(row, widths))
        ]
        print("| " + " | ".join(cells) + " |")
    print(separator)

    highest_record = max(student_records, key=lambda student: student.average)
    lowest_record = min(student_records, key=lambda student: student.average)
    class_average = sum(student.average for student in student_records) / len(student_records)

    print("\nClass Statistics")
    print(f"Highest average: {highest_record.average:.2f} ({highest_record.name})")
    print(f"Lowest average: {lowest_record.average:.2f} ({lowest_record.name})")
    print(f"Class average: {class_average:.2f}")
    search_student_records(student_records)


if __name__ == "__main__":
    main()