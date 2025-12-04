from functions.get_files_info import get_files_info as gfi



print(gfi("calculator", "."))
print(gfi("calculator", "pkg"))
print(gfi("calculator", "/bin"))
print(gfi("calculator", "../"))

