import shutil

src = "/home/ubuntu/major_project/DOC_VALIDATION"
dest = "/home/ubuntu/major_project/DOC_VALIDATION/DOC_VALIDATION_ZIP"
print("Zipping Starting!")
shutil.make_archive(dest, 'zip', src)
print("Zipping Completed!")

