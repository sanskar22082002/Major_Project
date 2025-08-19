import shutil

src = "/home/ubuntu/TEAM-4"
dest = "/home/ubuntu/TEAM-4/RAG_FINAL"
print("Zipping Started!")
shutil.make_archive(dest, 'zip', src)
print("Zipping Completed!")
