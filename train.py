import os
from tkinter import *
from tkinter import messagebox
import cv2
import numpy as np
from PIL import Image

from face_utils import (
    CLASSIFIER_PATH,
    DATA_DIR,
    create_back_button,
    create_image_label,
    get_db_connection,
    normalize_usn,
    preprocess_face,
    save_label_map,
)


class Train:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1530x790+0+0")
        self.root.title("Face Recognition System")

        title_lbl = Label(
            self.root,
            text="TRAIN DATA SET",
            font=("times new roman", 35, "bold"),
            bg="white",
            fg="darkgreen",
        )
        title_lbl.place(x=0, y=0, width=1530, height=45)
        create_back_button(title_lbl, self.root)

        f_lbl_top, self.photoimg_top = create_image_label(
            self.root,
            r"C:\Users\SHREYA S\OneDrive\Pictures\Screenshots\facial-recognition-collage-concept_23-2150038886.avif",
            (1530, 325),
            fallback_text="Face Dataset Training",
            bg="lightgray",
        )
        f_lbl_top.place(x=0, y=45, width=1530, height=325)

        # button
        b1_1 = Button(
            self.root,
            text="TRAIN DATA",
            command=self.train_classifiers,
            cursor="hand2",
            font=("times new roman", 30, "bold"),
            bg="blue",
            fg="white",
        )
        b1_1.place(x=565, y=380, width=400, height=60)

        f_lbl_bottom, self.photoimg_bottom = create_image_label(
            self.root,
            r"C:\Users\SHREYA S\OneDrive\Pictures\WhatsApp Image 2026-05-03 at 11.31.11 AM.jpeg",
            (1530, 325),
            fallback_text="LBPH Classifier Trainer",
            bg="lightgray",
        )
        f_lbl_bottom.place(x=0, y=450, width=1530, height=325)

    def _get_registered_usns(self):
        """Return set of normalized USNs from MySQL, or None if DB is unavailable."""
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("SELECT USN FROM student")
            rows = cur.fetchall()
            conn.close()
            return {normalize_usn(u) for (u,) in rows if str(u).strip()}
        except Exception:
            return None

    def train_classifiers(self):
        if not os.path.isdir(DATA_DIR):
            messagebox.showerror(
                "Error",
                f"Dataset directory not found:\n{DATA_DIR}\nPlease take student photo samples first.",
                parent=self.root,
            )
            return

        valid_db_usns = self._get_registered_usns()
        faces = []
        sample_usns = []
        skipped_orphan_usns = set()

        files = sorted(os.listdir(DATA_DIR))
        try:
            for file in files:
                if not file.lower().endswith((".jpg", ".jpeg", ".png")):
                    continue
                parts = file.split(".")
                if len(parts) < 4 or parts[0].lower() != "user":
                    continue

                usn = normalize_usn(parts[1])
                if not usn:
                    continue
                if valid_db_usns is not None and usn not in valid_db_usns:
                    skipped_orphan_usns.add(usn)
                    continue

                image_path = os.path.join(DATA_DIR, file)
                try:
                    img = Image.open(image_path).convert("L")
                    image_np = np.array(img, "uint8")
                except Exception:
                    continue

                processed = preprocess_face(image_np)
                if processed is None:
                    continue

                faces.append(processed)
                sample_usns.append(usn)
                cv2.imshow("Training Dataset", processed)
                cv2.waitKey(1)
        finally:
            cv2.destroyAllWindows()

        if not faces:
            if skipped_orphan_usns:
                messagebox.showerror(
                    "Training Error",
                    f"Found photos only for unregistered USN(s): {sorted(skipped_orphan_usns)}.\n"
                    "Please register the student with their USN (e.g. 4GW25CS097) and retake photo samples.",
                    parent=self.root,
                )
            else:
                messagebox.showerror(
                    "Training Error",
                    "No valid training face images found in the 'data' folder.",
                    parent=self.root,
                )
            return

        # Map each alphanumeric USN to a unique integer ID required by OpenCV LBPH
        unique_usns = sorted(set(sample_usns))
        usn_to_label = {usn: idx for idx, usn in enumerate(unique_usns, start=1)}
        label_to_usn = {idx: usn for usn, idx in usn_to_label.items()}
        ids_np = np.array([usn_to_label[u] for u in sample_usns], dtype=np.int32)

        try:
            clf = cv2.face.LBPHFaceRecognizer_create()
            clf.train(faces, ids_np)
            clf.write(CLASSIFIER_PATH)
            save_label_map(label_to_usn)
        except AttributeError:
            messagebox.showerror(
                "OpenCV Error",
                "Your OpenCV installation is missing the 'face' module (opencv-contrib-python).",
                parent=self.root,
            )
            return
        except Exception as ex:
            messagebox.showerror(
                "Training Error", f"Failed to train classifier:\n{ex}", parent=self.root
            )
            return

        msg = f"Training completed!\nTrained {len(faces)} samples for {len(unique_usns)} student(s): {unique_usns}"
        if skipped_orphan_usns:
            msg += f"\n\nNote: Skipped unregistered photo USN(s): {sorted(skipped_orphan_usns)}"
        messagebox.showinfo("Result", msg, parent=self.root)


if __name__ == "__main__":
    root = Tk()
    obj = Train(root)
    root.mainloop()
