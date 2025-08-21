# views.py
from django.shortcuts import render
from django.http import JsonResponse
import pandas as pd
import os
from django.core.files.storage import FileSystemStorage
from django.conf import settings

def index(request):
    print("Index view called")
    return render(request, 'index.html')

def merge_files(request):
    print("Merge files view called")

    if request.method == 'POST':
        try:
            file1 = request.FILES['file1']
            file2 = request.FILES['file2']

            fs = FileSystemStorage(location=settings.MEDIA_ROOT)
            file1_name = fs.save(file1.name, file1)
            file2_name = fs.save(file2.name, file2)

            # Load the Excel files, skipping any unnamed columns
            df1 = pd.read_excel(fs.path(file1_name), usecols=lambda col: 'Unnamed' not in col)
            df2 = pd.read_excel(fs.path(file2_name), usecols=lambda col: 'Unnamed' not in col)

            # Log the contents and original columns for debugging
            print("Contents of file 1:")
            print(df1)
            print("Original columns in file 1:", df1.columns.tolist())

            print("Contents of file 2:")
            print(df2)
            print("Original columns in file 2:", df2.columns.tolist())

            # Concatenate the DataFrames without changing the column names
            concatenated_df = pd.concat([df1, df2], ignore_index=True)

            # Reset S.no to be sequential
            concatenated_df.insert(0, 'S.no', range(1, len(concatenated_df) + 1))

            # Save to a new Excel file
            concatenated_file_name = 'concatenated_excel.xlsx'
            concatenated_file_path = os.path.join(settings.MEDIA_ROOT, concatenated_file_name)
            concatenated_df.to_excel(concatenated_file_path, index=False)

            # Log the merged contents
            print("Merged file contents:")
            print(concatenated_df)

            # Provide the URL to download the merged file
            file_url = settings.MEDIA_URL + concatenated_file_name
            return JsonResponse({'file_url': file_url})
        except Exception as e:
            print(f"Error occurred: {str(e)}")
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Invalid request'}, status=400)
