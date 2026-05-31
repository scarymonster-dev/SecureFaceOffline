import sqlite3
import os
import json
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes

class SecureOfflineDatabase:
    def __init__(self):
        # Dynamically locate the database folder relative to this file
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.db_path = os.path.join(base_dir, "database", "local_vault.db")
        
        # Ensure the database directory exists
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        # 16-Byte Key for AES encryption
        self.secret_key = b'SixteenByteKey!!' 
        
        self.create_table()

    def create_table(self):
        """Creates the local user vault table if it doesn't exist."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_vault (
                user_id TEXT PRIMARY KEY,
                encrypted_vector BLOB,
                nonce BLOB,
                tag BLOB
            )
        ''')
        conn.commit()
        conn.close()

    def _encrypt_data(self, data_list):
        """Encrypts Python lists (vectors) using AES-256 GCM mode."""
        json_data = json.dumps(data_list).encode('utf-8')
        cipher = AES.new(self.secret_key, AES.MODE_GCM)
        ciphertext, tag = cipher.encrypt_and_digest(json_data)
        return ciphertext, cipher.nonce, tag

    def _decrypt_data(self, ciphertext, nonce, tag):
        """Decrypts AES-256 protected blobs back into Python lists."""
        cipher = AES.new(self.secret_key, AES.MODE_GCM, nonce=nonce)
        plaintext = cipher.decrypt_and_verify(ciphertext, tag)
        return json.loads(plaintext.decode('utf-8'))

    def save_user(self, user_id, face_vector):
        """Encrypts and stores a new user record locally."""
        vector_list = face_vector.tolist()
        encrypted_vector, nonce, tag = self._encrypt_data(vector_list)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO user_vault (user_id, encrypted_vector, nonce, tag)
                VALUES (?, ?, ?, ?)
            ''', (user_id, encrypted_vector, nonce, tag))
            conn.commit()
            return True
        except Exception as e:
            print(f"[DB ERROR] Secure write failed: {e}")
            return False
        finally:
            conn.close()

    def load_all_users(self):
        """Retrieves and decrypts all user templates for comparison mapping."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT user_id, encrypted_vector, nonce, tag FROM user_vault')
        rows = cursor.fetchall()
        conn.close()
        
        decrypted_users = {}
        for row in rows:
            user_id, enc_vector, nonce, tag = row
            try:
                vector_list = self._decrypt_data(enc_vector, nonce, tag)
                decrypted_users[user_id] = vector_list
            except Exception as e:
                print(f"[SECURITY WARNING] Failed decrypting record for {user_id}: {e}")
                
        return decrypted_users