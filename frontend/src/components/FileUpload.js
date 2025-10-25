import React from 'react';
import { useDropzone } from 'react-dropzone';
import './FileUpload.css';

function FileUpload({ onUpload, loading }) {
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg'],
      'application/pdf': ['.pdf']
    },
    multiple: true,
    onDrop: onUpload
  });

  return (
    <div 
      {...getRootProps()} 
      className={`dropzone ${isDragActive ? 'active' : ''} ${loading ? 'loading' : ''}`}
    >
      <input {...getInputProps()} />
      {loading ? (
        <div className="loading-state">
          <div className="spinner"></div>
          <p>Processing files...</p>
        </div>
      ) : (
        <div className="upload-content">
          <div className="upload-icon">📁</div>
          {isDragActive ? (
            <p>Drop files here...</p>
          ) : (
            <>
              <p>Drag and drop receipts or invoices here</p>
              <p className="upload-hint">or click to select files</p>
              <p className="file-types">Accepts: PNG, JPG, JPEG, PDF</p>
            </>
          )}
        </div>
      )}
    </div>
  );
}

export default FileUpload;
