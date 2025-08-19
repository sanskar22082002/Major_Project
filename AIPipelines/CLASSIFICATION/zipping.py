import shutil

src = "/home/ubuntu/TEAM-3"
dest = "/home/ubuntu/TEAM-3/CLASSIFICATION"

print("Zipping Started!")
shutil.make_archive(dest, 'zip', src)
print("Zipping Completed!")

