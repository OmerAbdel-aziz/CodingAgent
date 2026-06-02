import inspect
import os
from collections.abc import Callable

from functions.get_file_content import get_file_content
from functions.get_files_info import get_files_info
from functions.run_python_file import run_python_file
from functions.write_file import write_file


def call_function(fc, verbose=False):
    function_name = fc["name"]
    args = dict(fc.get("args", {})) if fc.get("args") else {}
    args["working_directory"] = "./calculator"

    if verbose:
        print(f"Calling function: {function_name}({args})")
    else:
        print(f" - Calling function: {function_name}")

    function_map: dict[str, Callable[..., str]] = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "run_python_file": run_python_file,
        "write_file": write_file,
    }

    if function_name not in function_map:
        return {
            "name": function_name,
            "response": {"error": f"Unknown function: {function_name}"},
        }

    func = function_map[function_name]
    sig = inspect.signature(func)
    valid_args = {k: v for k, v in args.items() if k in sig.parameters}
    function_result = func(**valid_args)
    return {
        "name": function_name,
        "response": {"result": function_result},
    }
