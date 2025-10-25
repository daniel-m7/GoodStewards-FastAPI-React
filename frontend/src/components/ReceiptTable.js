import React, { useState } from 'react';
import axios from 'axios';
import './ReceiptTable.css';

const API_URL = 'http://localhost:8000';

function ReceiptTable({ receipts, onUpdate }) {
  const [editingId, setEditingId] = useState(null);
  const [editForm, setEditForm] = useState({});

  const handleEdit = (receipt) => {
    setEditingId(receipt.id);
    setEditForm({
      business_name: receipt.business_name,
      purchase_date: receipt.purchase_date,
      county: receipt.county,
      subtotal_amount: receipt.subtotal_amount,
      tax_amount: receipt.tax_amount,
      tax_rate: receipt.tax_rate,
      total_amount: receipt.total_amount,
      expense_category: receipt.expense_category,
      is_donation: receipt.is_donation
    });
  };

  const handleSave = async (receiptId) => {
    try {
      await axios.put(`${API_URL}/api/receipts/${receiptId}`, editForm);
      setEditingId(null);
      onUpdate();
    } catch (error) {
      console.error('Error updating receipt:', error);
      alert('Failed to update receipt');
    }
  };

  const handleDelete = async (receiptId) => {
    if (!window.confirm('Are you sure you want to delete this receipt?')) {
      return;
    }
    
    try {
      await axios.delete(`${API_URL}/api/receipts/${receiptId}`);
      onUpdate();
    } catch (error) {
      console.error('Error deleting receipt:', error);
      alert('Failed to delete receipt');
    }
  };

  const handleCancel = () => {
    setEditingId(null);
    setEditForm({});
  };

  const getConfidenceColor = (score) => {
    if (score >= 0.8) return '#28a745';
    if (score >= 0.7) return '#ffc107';
    return '#dc3545';
  };

  const counties = [
    'Durham', 'Wake', 'Orange', 'Mecklenburg', 'Forsyth', 
    'Guilford', 'Cumberland', 'New Hanover', 'Gaston', 'Union'
  ];

  const expenseCategories = [
    'Office Supplies', 'Equipment', 'Meals', 'Travel', 
    'Utilities', 'Maintenance', 'Other'
  ];

  return (
    <div className="receipt-table">
      <div className="table-header">
        <h2>Receipts ({receipts.length})</h2>
      </div>

      {receipts.length === 0 ? (
        <div className="empty-state">
          <p>No receipts yet. Upload files to get started.</p>
        </div>
      ) : (
        <div className="receipts-list">
          {receipts.map((receipt) => (
            <div key={receipt.id} className="receipt-card">
              {editingId === receipt.id ? (
                // Edit Mode
                <div className="edit-form">
                  <div className="form-row">
                    <div className="form-group">
                      <label>Business Name</label>
                      <input
                        type="text"
                        value={editForm.business_name || ''}
                        onChange={(e) => setEditForm({...editForm, business_name: e.target.value})}
                      />
                    </div>
                    <div className="form-group">
                      <label>Purchase Date</label>
                      <input
                        type="date"
                        value={editForm.purchase_date || ''}
                        onChange={(e) => setEditForm({...editForm, purchase_date: e.target.value})}
                      />
                    </div>
                  </div>

                  <div className="form-row">
                    <div className="form-group">
                      <label>County</label>
                      <select
                        value={editForm.county || ''}
                        onChange={(e) => setEditForm({...editForm, county: e.target.value})}
                      >
                        {counties.map(c => <option key={c} value={c}>{c}</option>)}
                      </select>
                    </div>
                    <div className="form-group">
                      <label>Expense Category</label>
                      <select
                        value={editForm.expense_category || ''}
                        onChange={(e) => setEditForm({...editForm, expense_category: e.target.value})}
                      >
                        {expenseCategories.map(c => <option key={c} value={c}>{c}</option>)}
                      </select>
                    </div>
                  </div>

                  <div className="form-row">
                    <div className="form-group">
                      <label>Subtotal</label>
                      <input
                        type="number"
                        step="0.01"
                        value={editForm.subtotal_amount || 0}
                        onChange={(e) => setEditForm({...editForm, subtotal_amount: parseFloat(e.target.value)})}
                      />
                    </div>
                    <div className="form-group">
                      <label>Tax Amount</label>
                      <input
                        type="number"
                        step="0.01"
                        value={editForm.tax_amount || 0}
                        onChange={(e) => setEditForm({...editForm, tax_amount: parseFloat(e.target.value)})}
                      />
                    </div>
                    <div className="form-group">
                      <label>Total</label>
                      <input
                        type="number"
                        step="0.01"
                        value={editForm.total_amount || 0}
                        onChange={(e) => setEditForm({...editForm, total_amount: parseFloat(e.target.value)})}
                      />
                    </div>
                  </div>

                  <div className="form-actions">
                    <button className="btn-save" onClick={() => handleSave(receipt.id)}>
                      💾 Save
                    </button>
                    <button className="btn-cancel" onClick={handleCancel}>
                      ❌ Cancel
                    </button>
                  </div>
                </div>
              ) : (
                // View Mode
                <>
                  <div className="receipt-header">
                    <div className="receipt-title">
                      <span className="doc-icon">
                        {receipt.document_type === 'invoice' ? '📄' : '🧾'}
                      </span>
                      <h3>{receipt.business_name}</h3>
                      <span 
                        className="confidence-badge"
                        style={{backgroundColor: getConfidenceColor(receipt.confidence_score)}}
                      >
                        {Math.round(receipt.confidence_score * 100)}%
                      </span>
                    </div>
                    <div className="receipt-actions">
                      <button className="btn-edit" onClick={() => handleEdit(receipt)}>
                        ✏️ Edit
                      </button>
                      <button className="btn-delete" onClick={() => handleDelete(receipt.id)}>
                        🗑️ Delete
                      </button>
                    </div>
                  </div>

                  <div className="receipt-details">
                    <div className="detail-group">
                      <span className="label">Date:</span>
                      <span className="value">{receipt.purchase_date}</span>
                    </div>
                    <div className="detail-group">
                      <span className="label">County:</span>
                      <span className="value">{receipt.county}</span>
                    </div>
                    <div className="detail-group">
                      <span className="label">Category:</span>
                      <span className="value">{receipt.expense_category}</span>
                    </div>
                  </div>

                  <div className="receipt-amounts">
                    <div className="amount-item">
                      <span className="amount-label">Subtotal</span>
                      <span className="amount-value">${receipt.subtotal_amount?.toFixed(2)}</span>
                    </div>
                    <div className="amount-item">
                      <span className="amount-label">Tax</span>
                      <span className="amount-value">${receipt.tax_amount?.toFixed(2)}</span>
                    </div>
                    <div className="amount-item total">
                      <span className="amount-label">Total</span>
                      <span className="amount-value">${receipt.total_amount?.toFixed(2)}</span>
                    </div>
                  </div>

                  {receipt.order_number && (
                    <div className="invoice-info">
                      <small>Order #: {receipt.order_number}</small>
                    </div>
                  )}
                </>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default ReceiptTable;
