import pandas as pd
import os
import sys

def preprocess_data(input_path, output_path):
    # 1. Load Data
    print(f"--- MEMUAI PROSES ---")
    print(f"Mencoba memuat data dari: {input_path}")
    
    try:
        df = pd.read_csv(input_path)
        print("Data berhasil dimuat!")
    except FileNotFoundError:
        print(f"\n[ERROR FATAL] File tidak ditemukan di: {input_path}")
        print("Pastikan nama file di folder 'fraud_dataset_raw' benar-benar 'credit_card_fraud_dataset.csv'")
        sys.exit(1) # Berhenti jika file tidak ada

    # DEBUG: Cetak nama kolom asli untuk pengecekan
    print(f"\nNama kolom asli di CSV: {list(df.columns)}")
    
    # 2. FIX: Normalisasi Nama Kolom (Mengatasi Typo/Nama Terpotong)
    df.columns = df.columns.str.strip() # Hapus spasi di awal/akhir nama kolom
    
    # Logika Cerdas: Mencari kolom berdasarkan isi/dugaan nama
    # Kita cari kolom yang namanya mengandung "Transact" dan isinya teks (seperti 'refund'/'purchase')
    
    # Reset mapping
    rename_map = {}
    
    # Deteksi kolom 'Transaction_Type' (biasanya kolom ke-5 di gambar Anda, isinya refund/purchase)
    for col in df.columns:
        # Jika nama kolom mengandung 'Transact' DAN bukan ID (biasanya ID angka), kita anggap Tipe
        # Atau jika di gambar Anda, kolom tipe ada di urutan tertentu.
        # Mari kita pakai mapping manual yang aman berdasarkan screenshot Anda:
        if col == 'Transactio' or col == 'Transaction' or col == 'TransactionType':
             # Cek isi data pertama untuk memastikan ini bukan ID atau Waktu
             first_val = str(df[col].iloc[0])
             if first_val.replace('.','').isdigit(): 
                 pass # Ini angka, mungkin ID atau Amount
             elif ':' in first_val:
                 pass # Ini waktu (ada titik dua)
             else:
                 rename_map[col] = 'Transaction_Type' # Ini teks (refund/purchase)
    
    # Mapping eksplisit jika nama kolom terpotong persis seperti screenshot
    # Sesuaikan baris ini jika pandas membaca nama yang unik
    # Contoh: df.rename(columns={'Transactio.2': 'Transaction_Type'}, inplace=True)
    
    # Jika logika di atas terlalu rumit, kita rename manual semua kolom jika jumlahnya pas 7
    if len(df.columns) == 7:
        print("\nMendeteksi 7 kolom, melakukan rename otomatis sesuai urutan gambar...")
        df.columns = [
            'TransactionID',   # Kolom 1
            'TransactionTime', # Kolom 2
            'Amount',          # Kolom 3
            'MerchantID',      # Kolom 4
            'Transaction_Type',# Kolom 5 (refund/purchase)
            'Location',        # Kolom 6
            'IsFraud'          # Kolom 7
        ]
    
    print(f"Nama kolom setelah diperbaiki: {list(df.columns)}")

    # 3. Cleaning Standar
    # Drop kolom yang tidak diperlukan untuk training
    cols_to_drop = ['TransactionID', 'TransactionTime', 'MerchantID']
    # Hanya drop jika kolomnya benar-benar ada
    cols_to_drop = [c for c in df.columns if c in cols_to_drop]
    if cols_to_drop:
        df = df.drop(columns=cols_to_drop)
        print(f"Kolom didrop: {cols_to_drop}")
    
    # 4. Encoding (One-Hot Encoding)
    cols_to_encode = []
    
    # Cek kolom kategorikal yang tersedia
    if 'Transaction_Type' in df.columns:
        cols_to_encode.append('Transaction_Type')
    if 'Location' in df.columns:
        cols_to_encode.append('Location')
    
    if cols_to_encode:
        print(f"Melakukan encoding untuk: {cols_to_encode}")
        df = pd.get_dummies(df, columns=cols_to_encode, drop_first=True)
    
    # 5. Simpan Hasil
    os.makedirs(output_path, exist_ok=True)
    output_file = os.path.join(output_path, "train_processed.csv")
    df.to_csv(output_file, index=False)
    print(f"\n[SUKSES] Data bersih disimpan di: {output_file}")

if __name__ == "__main__":
    # NAMA FILE YANG SUDAH DIPERBARUI
    input_file = "../fraud_dataset_raw/credit_card_fraud_dataset.csv"
    output_folder = "fraud_dataset_preprocessing"
    
    preprocess_data(input_file, output_folder)