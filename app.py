import streamlit as st
import face_recognition
import numpy as np
import json
import os

st.title("🗳️ Face Recognition Voting System")

# Create folder if not exists
if not os.path.exists("faces"):
    os.makedirs("faces")

# Create JSON if not exists
if not os.path.exists("users.json"):
    with open("users.json", "w") as f:
        json.dump([], f)

menu = st.sidebar.selectbox("Menu", ["Register", "Vote"])

# ----------- SAVE IMAGE -----------
def save_image(file, name):
    path = f"faces/{name}.jpg"
    with open(path, "wb") as f:
        f.write(file.getbuffer())
    return path

# ----------- SAVE USER -----------
def save_user(user):
    with open("users.json", "r+") as f:
        data = json.load(f)
        data.append(user)
        f.seek(0)
        json.dump(data, f, indent=4)

# ----------- LOAD USERS -----------
def load_users():
    with open("users.json", "r") as f:
        return json.load(f)

# ----------- UPDATE VOTE -----------
def update_vote(name):
    with open("users.json", "r+") as f:
        data = json.load(f)
        for user in data:
            if user["name"] == name:
                user["voted"] = True
        f.seek(0)
        json.dump(data, f, indent=4)

# ----------- REGISTER -----------
if menu == "Register":
    st.header("Register Voter")

    name = st.text_input("Name")
    age = st.number_input("Age")
    photo = st.file_uploader("Upload Photo")

    if st.button("Register"):
        if name and photo:
            image = face_recognition.load_image_file(photo)
            encodings = face_recognition.face_encodings(image)

            if len(encodings) == 0:
                st.error("❌ Face not detected!")
            else:
                encoding = encodings[0].tolist()

                path = save_image(photo, name)

                user = {
                    "name": name,
                    "age": age,
                    "image": path,
                    "encoding": encoding,
                    "voted": False
                }

                save_user(user)

                st.success("✅ Registered Successfully!")
        else:
            st.warning("⚠️ Enter all details")

# ----------- VOTING -----------
elif menu == "Vote":
    st.header("Vote Now")

    camera = st.camera_input("Capture Face")

    if camera:
        with st.spinner("Detecting face..."):
            img = face_recognition.load_image_file(camera)
            encodings = face_recognition.face_encodings(img)

            if len(encodings) == 0:
                st.error("❌ No face detected")
            else:
                unknown = encodings[0]
                users = load_users()

                found = False

                for user in users:
                    stored = np.array(user["encoding"])
                    match = face_recognition.compare_faces([stored], unknown)

                    if match[0]:
                        found = True

                        if user["voted"]:
                            st.error("❌ Already Voted")
                        else:
                            st.success(f"✅ Welcome {user['name']}")

                            if st.button("Cast Vote"):
                                update_vote(user["name"])
                                st.success("🎉 Vote Submitted")

                        break

                if not found:
                    st.warning("⚠️ Face not registered")