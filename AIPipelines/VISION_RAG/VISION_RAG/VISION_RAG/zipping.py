import shutil

src = "/home/ubuntu/major_project/ENTITIES_METADATA"
dest = "/home/ubuntu/major_project/ENTITIES_METADATA/ENTITIES_AND_METADATA_ZIP"
print("Zipping Starting!")
shutil.make_archive(dest, 'zip', src)
print("Zipping Completed!")

