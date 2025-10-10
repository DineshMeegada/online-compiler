import uuid
import sys
import subprocess
from django.conf import settings
from django.shortcuts import render
from pathlib import Path

from submit.forms import CodeSubmissionForm

# Create your views here.
def submit(request):
    form = CodeSubmissionForm(request.POST)
    if (request.method == "POST"):
        if form.is_valid():
            submission = form.save()

            print(submission.language)
            print(submission.input_data)
            # print(submission.code)

            output = run_code(submission.language, submission.code, submission.input_data)

            submission.output_data = output
            submission.save()
            return render(request, "result.html", {"submission": submission})
        else :
            form = CodeSubmissionForm()
    
    return render(request, "index.html", {"form": form})


def run_code(language, code, input_data):
    project_path = Path(settings.BASE_DIR)
    directories = ["codes", "inputs", "outputs"]

    for directory in directories:
        dir_path = project_path / directory
        if not dir_path.exists():
            dir_path.mkdir(parents=True, exist_ok=True)
        
    codes_dir = project_path / "codes"
    inputs_dir = project_path / "inputs"
    outputs_dir = project_path / "outputs"

    unique = str(uuid.uuid4())

    ext_map = {
        "cpp": "cpp",
        "python": "py"
    }
    ext = ext_map.get(language, language)

    code_file_name = f"{unique}.{ext}"
    input_file_name = f"{unique}.txt"
    output_file_name = f"{unique}_output.txt"

    code_file_path = codes_dir / code_file_name
    input_file_path = inputs_dir / input_file_name
    output_file_path = outputs_dir / output_file_name

    with open(code_file_path, "w", encoding="utf-8") as code_file:
        code_file.write(code)

    with open(input_file_path, "w", encoding="utf-8") as input_file:
        input_file.write(input_data)

    with open(output_file_path, "w", encoding="utf-8") as output_file:
        pass

    try:
        if (language == "cpp"):
            executable_path = codes_dir / f"{unique}"
            compile_result = subprocess.run (
                ["g++", str(code_file_path), "-o", str(executable_path)],
                capture_output=True,
                text=True,
            )
            
            if compile_result.returncode == 0:
                with open(input_file_path, "r") as input_file:
                    with open(output_file_path, "w") as output_file:
                        run_result = subprocess.run (
                            [str(executable_path)],
                            stdin = input_file,
                            stdout = output_file,
                        )
        elif (language == "python"):
            with open(input_file_path, "r") as input_file:
                with open(output_file_path, "a", encoding="utf-8") as output_file:
                    result = subprocess.run (
                        [sys.executable, str(code_file_path)],
                        stdin=input_file,
                        stdout=output_file,
                        stderr=output_file,
                        text=True,
                    )
        else :
            with open(output_file_path, "a", encoding="utf-8") as output_file:
                output_file.write(f"\nError: Unsupported language '{language}'\n")

    except subprocess.TimeoutExpired as e:
        with open(output_file_path, "a", encoding="utf-8") as output_file:
            output_file.write(f"\nTimeoutExpired: {e}\n")
    except Exception as e:
        with open(output_file_path, "a", encoding="utf-8") as output_file:
            output_file.write(f"\nError: {e}\n")


    with open(output_file_path, "r") as output_file:
        output_data = output_file.read()
    
    return output_data