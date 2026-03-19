from roboflow import Roboflow

rf = Roboflow(api_key="AIzaSyDQ2scV9s7lkEcUEnzirxxHiyF52rcig8I")
project = rf.workspace().project("license-plate-recognition-rxg4e")
model = project.version(4).model