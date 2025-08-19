import shutil

src = "/home/ubuntu/TEAM-2"
dest = "/home/ubuntu/TEAM-2/SUMMARIZATION"
print("Zipping Starting!")
shutil.make_archive(dest, 'zip', src)
print("Zipping Completed!")

