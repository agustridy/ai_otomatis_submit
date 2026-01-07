# auto_fill_playwright.py - Alternatif tanpa browser-use
import asyncio
import pandas as pd
from playwright.async_api import async_playwright
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

class FormAutomationPlaywright:
    def __init__(self, excel_file, target_url):
        self.excel_file = excel_file
        self.target_url = target_url
        self.results = []
        
    def load_data(self):
        """Load data dari Excel"""
        try:
            df = pd.read_excel(self.excel_file)
            print(f"✓ Berhasil load {len(df)} data dari {self.excel_file}")
            print(f"Kolom: {list(df.columns)}")
            return df
        except Exception as e:
            print(f"✗ Error loading Excel: {str(e)}")
            return None
    
    async def fill_single_form(self, page, row_data, index):
        """Mengisi satu form dengan Playwright"""
        try:
            # Konversi data ke string dan handle NaN
            nomor = str(row_data['nomor']) if pd.notna(row_data['nomor']) else ''
            nama = str(row_data['nama']) if pd.notna(row_data['nama']) else ''
            alamat = str(row_data['alamat']) if pd.notna(row_data['alamat']) else ''
            hp = str(row_data['hp']) if pd.notna(row_data['hp']) else ''
            
            print(f"\n{'='*60}")
            print(f"Memproses data #{index + 1}: {nama}")
            print(f"{'='*60}")
            
            # Navigate ke URL
            await page.goto(self.target_url, wait_until='networkidle')
            
            # Wait for form to be visible
            await page.wait_for_selector('#nomor', state='visible', timeout=5000)
            
            # Isi form dengan delay natural
            await page.fill('#nomor', nomor)
            await asyncio.sleep(0.3)
            
            await page.fill('#nama', nama)
            await asyncio.sleep(0.3)
            
            await page.fill('#alamat', alamat)
            await asyncio.sleep(0.3)
            
            await page.fill('#hp', hp)
            await asyncio.sleep(0.5)
            
            # Submit form
            await page.click('button[type="submit"]')
            
            # Wait for response (alert atau message)
            try:
                # Wait untuk alert success muncul
                await page.wait_for_selector('.alert-success', timeout=5000)
                success_msg = await page.text_content('.alert-success')
                print(f"✓ Berhasil: {success_msg}")
                
                self.results.append({
                    'index': index + 1,
                    'nama': nama,
                    'status': 'success',
                    'message': success_msg,
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })
                
            except Exception as e:
                # Check untuk error alert
                try:
                    error_msg = await page.text_content('.alert-error')
                    print(f"⚠ Error dari server: {error_msg}")
                    self.results.append({
                        'index': index + 1,
                        'nama': nama,
                        'status': 'failed',
                        'message': error_msg,
                        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    })
                except:
                    print(f"✓ Form submitted (no confirmation message)")
                    self.results.append({
                        'index': index + 1,
                        'nama': nama,
                        'status': 'success',
                        'message': 'Submitted without confirmation',
                        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    })
            
            # Delay antar submission
            await asyncio.sleep(2)
            
            return True
            
        except Exception as e:
            error_msg = str(e)
            print(f"✗ Error untuk {nama}: {error_msg}")
            self.results.append({
                'index': index + 1,
                'nama': nama,
                'status': 'failed',
                'message': error_msg,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            return False
    
    async def process_all(self):
        """Proses semua data dari Excel"""
        df = self.load_data()
        
        if df is None:
            return
        
        print(f"\n🚀 Memulai otomasi untuk {len(df)} data...")
        print(f"Target URL: {self.target_url}\n")
        
        async with async_playwright() as p:
            # Launch browser
            browser = await p.chromium.launch(headless=False)  # Set True untuk headless
            context = await browser.new_context()
            page = await context.new_page()
            
            try:
                for index, row in df.iterrows():
                    await self.fill_single_form(page, row, index)
            
            finally:
                await browser.close()
        
        # Simpan hasil
        self.save_results()
        self.show_summary()
    
    def save_results(self):
        """Simpan hasil ke file CSV"""
        results_df = pd.DataFrame(self.results)
        filename = f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        results_df.to_csv(filename, index=False)
        print(f"\n📄 Hasil disimpan ke: {filename}")
    
    def show_summary(self):
        """Tampilkan summary hasil"""
        success_count = sum(1 for r in self.results if r['status'] == 'success')
        failed_count = len(self.results) - success_count
        
        print(f"\n{'='*60}")
        print(f"📊 SUMMARY")
        print(f"{'='*60}")
        print(f"Total data: {len(self.results)}")
        print(f"✓ Berhasil: {success_count}")
        print(f"✗ Gagal: {failed_count}")
        print(f"{'='*60}\n")

async def main():
    EXCEL_FILE = "data_pendaftar.xlsx"
    TARGET_URL = "http://localhost:5000"
    
    automation = FormAutomationPlaywright(EXCEL_FILE, TARGET_URL)
    await automation.process_all()

if __name__ == "__main__":
    asyncio.run(main())