;(function() {
  const $ = (sel) => document.querySelector(sel)

  const els = {
    newInvoiceBtn: $('#newInvoiceBtn'),
    printBtn: $('#printBtn'),
    addItemBtn: $('#addItemBtn'),
    itemsBody: $('#itemsBody'),
    subtotal: $('#subtotal'),
    taxTotal: $('#taxTotal'),
    grandTotal: $('#grandTotal'),
    discountInput: $('#discountInput'),
    discountType: $('#discountType'),
    discountAmount: $('#discountAmount'),
    invoiceDate: $('#invoiceDate'),
    billHistoryBtn: $('#billHistoryBtn'),
    saveBillBtn: $('#saveBillBtn'),
    analyticsBtn: $('#analyticsBtn'),
    analyticsModal: $('#analyticsModal'),
    closeAnalyticsBtn: $('#closeAnalyticsBtn'),
    refreshAnalyticsBtn: $('#refreshAnalyticsBtn'),
    billHistoryModal: $('#billHistoryModal'),
    closeHistoryBtn: $('#closeHistoryBtn'),
    billDetailsModal: $('#billDetailsModal'),
    closeDetailsBtn: $('#closeDetailsBtn'),
    billHistoryBody: $('#billHistoryBody'),
    searchBills: $('#searchBills'),
    refreshBillsBtn: $('#refreshBillsBtn'),
    customerSearch: $('#customerSearch'),
    customerResults: $('#customerResults'),
    saveCustomerBtn: $('#saveCustomerBtn'),
    clearCustomerBtn: $('#clearCustomerBtn'),
  }

  const API_BASE = 'http://localhost:8000'

  const STORAGE_KEY = 'skbill:data:v1'

  function formatMoney(v) {
    return Number(v || 0).toFixed(2)
  }

  // API Functions
  async function apiRequest(url, options = {}) {
    try {
      const response = await fetch(`${API_BASE}${url}`, {
        headers: {
          'Content-Type': 'application/json',
          ...options.headers
        },
        ...options
      })
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }
      
      return await response.json()
    } catch (error) {
      console.error('API request failed:', error)
      throw error
    }
  }

  async function getBills() {
    return await apiRequest('/bills')
  }

  async function getBill(billId) {
    return await apiRequest(`/bills/${billId}`)
  }

  async function createBill(billData) {
    return await apiRequest('/bills', {
      method: 'POST',
      body: JSON.stringify(billData)
    })
  }

  async function getAnalytics(period = 'day') {
    return await apiRequest(`/analytics/summary?period=${period}`)
  }

  async function getProductSales(period = 'day') {
    return await apiRequest(`/analytics/products?period=${period}`)
  }

  async function searchCustomers(query) {
    return await apiRequest(`/customers/search?q=${encodeURIComponent(query)}`)
  }

  async function createCustomer(customerData) {
    return await apiRequest('/customers', {
      method: 'POST',
      body: JSON.stringify(customerData)
    })
  }

  // Bill History Functions
  async function loadBillHistory() {
    try {
      const bills = await getBills()
      displayBillHistory(bills)
    } catch (error) {
      console.error('Failed to load bill history:', error)
      els.billHistoryBody.innerHTML = '<tr><td colspan="6" style="text-align: center; color: var(--danger);">Failed to load bills. Make sure backend is running.</td></tr>'
    }
  }

  function displayBillHistory(bills) {
    if (!bills || bills.length === 0) {
      els.billHistoryBody.innerHTML = '<tr><td colspan="6" style="text-align: center; color: var(--muted);">No bills found</td></tr>'
      return
    }

    els.billHistoryBody.innerHTML = bills.map(bill => {
      const date = new Date(bill.bill_date).toLocaleDateString()
      const itemCount = bill.items ? bill.items.length : 0
      const itemSummary = bill.items && bill.items.length > 0 
        ? bill.items.slice(0, 2).map(item => item.description || 'Item').join(', ') + (bill.items.length > 2 ? '...' : '')
        : 'No items'

      return `
        <tr>
          <td>${bill.bill_number || `#${bill.id}`}</td>
          <td>${date}</td>
          <td>${bill.customer_name || 'N/A'}</td>
          <td>
            <div>${itemSummary}</div>
            <div class="history-item-count">${itemCount} item(s)</div>
          </td>
          <td>₹${formatMoney(bill.grand_total)}</td>
          <td>
            <button class="view-bill-btn" onclick="viewBillDetails(${bill.id})">View</button>
          </td>
        </tr>
      `
    }).join('')
  }

  async function viewBillDetails(billId) {
    try {
      const bill = await getBill(billId)
      displayBillDetails(bill)
      els.billDetailsModal.style.display = 'block'
    } catch (error) {
      console.error('Failed to load bill details:', error)
      alert('Failed to load bill details')
    }
  }

  function displayBillDetails(bill) {
    const date = new Date(bill.bill_date).toLocaleDateString()
    const itemsHtml = bill.items ? bill.items.map(item => `
      <tr>
        <td>${item.description || 'N/A'}</td>
        <td>${item.quantity}</td>
        <td>₹${formatMoney(item.unit_price)}</td>
        <td>${item.tax_rate}%</td>
        <td>₹${formatMoney(item.line_total)}</td>
      </tr>
    `).join('') : ''

    $('#billDetailsContent').innerHTML = `
      <div class="bill-details">
        <div class="bill-header">
          <h3>${bill.bill_number || `Bill #${bill.id}`}</h3>
          <p>Date: ${date}</p>
        </div>
        
        <div class="customer-info">
          <h4>Customer</h4>
          <p><strong>Name:</strong> ${bill.customer_name || 'N/A'}</p>
          <p><strong>Phone:</strong> ${bill.customer_phone || 'N/A'}</p>
          <p><strong>Address:</strong> ${bill.customer_address || 'N/A'}</p>
        </div>

        <div class="items-table">
          <h4>Items</h4>
          <div class="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>Description</th>
                  <th>Qty</th>
                  <th>Unit Price</th>
                  <th>Tax</th>
                  <th>Total</th>
                </tr>
              </thead>
              <tbody>
                ${itemsHtml}
              </tbody>
            </table>
          </div>
        </div>

        <div class="bill-totals">
          <div class="row">
            <span>Subtotal:</span>
            <span>₹${formatMoney(bill.subtotal)}</span>
          </div>
          <div class="row">
            <span>Tax Total:</span>
            <span>₹${formatMoney(bill.tax_total)}</span>
          </div>
          <div class="row">
            <span>Discount:</span>
            <span>₹${formatMoney(bill.discount_amount)}</span>
          </div>
          <div class="row grand">
            <span>Grand Total:</span>
            <span>₹${formatMoney(bill.grand_total)}</span>
          </div>
        </div>

        ${bill.notes ? `<div class="notes"><h4>Notes</h4><p>${bill.notes}</p></div>` : ''}
      </div>
    `
  }

  function filterBills(searchTerm) {
    const rows = els.billHistoryBody.querySelectorAll('tr')
    rows.forEach(row => {
      const text = row.textContent.toLowerCase()
      const matches = text.includes(searchTerm.toLowerCase())
      row.style.display = matches ? '' : 'none'
    })
  }

  // Analytics Functions
  let currentAnalyticsPeriod = 'day'

  async function loadAnalytics(period = 'day') {
    try {
      currentAnalyticsPeriod = period
      const [analytics, productSales] = await Promise.all([
        getAnalytics(period),
        getProductSales(period)
      ])
      
      displayAnalyticsSummary(analytics)
      displayProductSales(productSales)
      
      // Update active period button
      document.querySelectorAll('.period-btn').forEach(btn => {
        btn.classList.remove('active')
        if (btn.dataset.period === period) {
          btn.classList.add('active')
        }
      })
    } catch (error) {
      console.error('Failed to load analytics:', error)
      $('#analyticsSummary').innerHTML = '<div style="text-align: center; color: var(--danger);">Failed to load analytics. Make sure backend is running.</div>'
      $('#productSalesBody').innerHTML = '<tr><td colspan="5" style="text-align: center; color: var(--danger);">Failed to load product sales.</td></tr>'
    }
  }

  function displayAnalyticsSummary(analytics) {
    const periodNames = {
      'day': 'Today',
      'week': 'This Week',
      'month': 'This Month'
    }
    
    $('#analyticsSummary').innerHTML = `
      <div class="summary-card">
        <h4>Total Collection</h4>
        <p class="value">₹${formatMoney(analytics.total_collection)}</p>
        <p class="subtitle">${periodNames[analytics.period]}</p>
      </div>
      <div class="summary-card">
        <h4>Total Bills</h4>
        <p class="value">${analytics.total_bills}</p>
        <p class="subtitle">${analytics.total_items} items sold</p>
      </div>
      <div class="summary-card">
        <h4>Average Bill</h4>
        <p class="value">₹${formatMoney(analytics.average_bill_amount)}</p>
        <p class="subtitle">Per bill amount</p>
      </div>
      <div class="summary-card">
        <h4>Tax Collected</h4>
        <p class="value">₹${formatMoney(analytics.total_tax)}</p>
        <p class="subtitle">Total tax amount</p>
      </div>
      <div class="summary-card">
        <h4>Discount Given</h4>
        <p class="value">₹${formatMoney(analytics.total_discount)}</p>
        <p class="subtitle">Total discounts</p>
      </div>
    `
  }

  function displayProductSales(productSales) {
    if (!productSales || productSales.length === 0) {
      $('#productSalesBody').innerHTML = '<tr><td colspan="5" style="text-align: center; color: var(--muted);">No sales data available</td></tr>'
      return
    }

    $('#productSalesBody').innerHTML = productSales.map(item => `
      <tr>
        <td>${item.product_name}</td>
        <td>${item.package_label}</td>
        <td class="number">${item.total_quantity}</td>
        <td class="number">${item.order_count}</td>
        <td class="number">₹${formatMoney(item.total_amount)}</td>
      </tr>
    `).join('')
  }

  // Customer Management Functions
  let customerSearchTimeout

  async function handleCustomerSearch(e) {
    const query = e.target.value.trim()
    
    clearTimeout(customerSearchTimeout)
    
    if (query.length < 2) {
      els.customerResults.style.display = 'none'
      return
    }
    
    customerSearchTimeout = setTimeout(async () => {
      try {
        const customers = await searchCustomers(query)
        displayCustomerResults(customers)
      } catch (error) {
        console.error('Failed to search customers:', error)
        els.customerResults.style.display = 'none'
      }
    }, 300)
  }

  function displayCustomerResults(customers) {
    if (customers.length === 0) {
      els.customerResults.innerHTML = '<div class="customer-result-item">No customers found</div>'
    } else {
      els.customerResults.innerHTML = customers.map(customer => `
        <div class="customer-result-item" onclick="selectCustomer(${JSON.stringify(customer).replace(/"/g, '&quot;')})">
          <div class="customer-result-name">
            ${customer.name}
            <span class="customer-result-type">${customer.customer_type}</span>
          </div>
          <div class="customer-result-details">
            📞 ${customer.phone} | 💰 ₹${formatMoney(customer.total_purchases)} | 📅 ${customer.last_purchase_date ? new Date(customer.last_purchase_date).toLocaleDateString() : 'Never'}
          </div>
        </div>
      `).join('')
    }
    
    els.customerResults.style.display = 'block'
  }

  function selectCustomer(customer) {
    $('#customerName').value = customer.name
    $('#customerPhone').value = customer.phone
    $('#customerAddress').value = customer.address || ''
    
    // Apply customer discount if any
    if (customer.discount_percentage > 0) {
      els.discountInput.value = customer.discount_percentage
      els.discountType.value = 'percent'
      recalc()
    }
    
    els.customerResults.style.display = 'none'
    els.customerSearch.value = ''
  }

  async function saveNewCustomer() {
    const name = $('#customerName').value.trim()
    const phone = $('#customerPhone').value.trim()
    
    if (!name || !phone) {
      alert('Please enter customer name and phone number')
      return
    }
    
    try {
      const customerData = {
        name: name,
        phone: phone,
        address: $('#customerAddress').value.trim(),
        customer_type: 'regular',
        discount_percentage: 0
      }
      
      await createCustomer(customerData)
      alert('Customer saved successfully!')
    } catch (error) {
      console.error('Failed to save customer:', error)
      if (error.message.includes('already exists')) {
        alert('Customer with this phone number already exists')
      } else {
        alert('Failed to save customer')
      }
    }
  }

  function clearCustomer() {
    $('#customerName').value = ''
    $('#customerPhone').value = ''
    $('#customerAddress').value = ''
    els.discountInput.value = 0
    els.discountType.value = 'flat'
    els.customerResults.style.display = 'none'
    els.customerSearch.value = ''
    recalc()
  }

  // Make selectCustomer global for onclick handlers
  window.selectCustomer = selectCustomer

  const PRODUCT_CATALOG = [
    {
      id: 'peanut',
      name: 'Peanut',
      sku: 'PNT',
      tax: 5,
      packages: [
        { id: 'pnt-100', label: '100 g', grams: 100, price: 15 },
        { id: 'pnt-250', label: '250 g', grams: 250, price: 40 },
        { id: 'pnt-500', label: '500 g', grams: 500, price: 75 },
        { id: 'pnt-1000', label: '1 kg', grams: 1000, price: 150 },
      ],
    },
    {
      id: 'chana',
      name: 'Chana',
      sku: 'CHN',
      tax: 5,
      packages: [
        { id: 'chn-250', label: '250 g', grams: 250, price: 40 },
        { id: 'chn-500', label: '500 g', grams: 500, price: 60 },
        { id: 'chn-1000', label: '1 kg', grams: 1000, price: 120 },
        { id: 'chn-5000', label: '5 kg', grams: 5000, price: 600 },
      ],
    },
    {
      id: 'farsan',
      name: 'Farsan',
      sku: 'FRS',
      tax: 0,
      packages: [
        { id: 'frs-1000', label: '1 kg', grams: 1000, price: 160 },
        { id: 'frs-500', label: '500 g', grams: 500, price: 80 },
        { id: 'frs-250', label: '250 g', grams: 250, price: 40 },
      ],
    },
  ]


  function createRow(item = {}) {
    const idx = els.itemsBody.children.length + 1
    const tr = document.createElement('tr')
    const productOptions = [`<option value="">Select product</option>`]
    PRODUCT_CATALOG.forEach(p => {
      productOptions.push(`<option value="${p.id}"${item.productId === p.id ? ' selected' : ''}>${p.name}</option>`) 
    })
    const packageOptions = [`<option value="">Select package</option>`]
    let selectedProduct = PRODUCT_CATALOG.find(p => p.id === item.productId)
    if (selectedProduct) {
      selectedProduct.packages.forEach(pk => {
        packageOptions.push(`<option value="${pk.id}"${item.packageId === pk.id ? ' selected' : ''}>${pk.label}</option>`)
      })
    }
    tr.innerHTML = `
      <td>${idx}</td>
      <td>
        <select class="product">${productOptions.join('')}</select>
      </td>
      <td>
        <select class="package">${packageOptions.join('')}</select>
      </td>
      <td><input type="text" class="desc" placeholder="Item description" value="${item.desc || ''}"></td>
      <td><input type="text" class="sku" placeholder="HSN/SKU" value="${item.sku || ''}"></td>
      <td><input type="number" min="0" step="1" class="qty number" value="${item.qty ?? 1}"></td>
      <td><input type="number" min="0" step="0.01" class="price number" value="${item.price ?? 0}"></td>
      <td><input type="number" min="0" step="0.01" class="tax number" value="${item.tax ?? 0}"></td>
      <td class="line-total number">0.00</td>
      <td class="actions">
        <button class="icon-btn icon-danger" title="Remove">✕</button>
      </td>
    `
    els.itemsBody.appendChild(tr)
    return tr
  }

  function recalc() {
    let subtotal = 0 // sum of qty*price
    let taxTotal = 0 // sum of tax on base
    const rows = [...els.itemsBody.querySelectorAll('tr')]
    rows.forEach((tr, i) => {
      tr.children[0].textContent = String(i + 1)
      const qty = parseFloat(tr.querySelector('.qty').value) || 0
      const price = parseFloat(tr.querySelector('.price').value) || 0
      const tax = parseFloat(tr.querySelector('.tax').value) || 0
      const base = qty * price
      const taxAmt = (base * tax) / 100
      const lineTotal = base + taxAmt
      tr.querySelector('.line-total').textContent = formatMoney(lineTotal)
      subtotal += base
      taxTotal += taxAmt
    })

    els.subtotal.textContent = formatMoney(subtotal)
    els.taxTotal.textContent = formatMoney(taxTotal)
    const discountVal = parseFloat(els.discountInput.value) || 0
    const discount = els.discountType.value === 'percent' ? (subtotal * discountVal) / 100 : discountVal
    els.discountAmount.textContent = formatMoney(discount)
    const taxableBase = Math.max(0, subtotal - discount)
    const grand = taxableBase + taxTotal
    els.grandTotal.textContent = formatMoney(grand)

    persist()
  }

  function persist() {
    const data = serialize()
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(data)) } catch (e) {}
  }

  async function saveBillToBackend() {
    const data = serialize()
    if (!data.customerName && (!data.items || data.items.length === 0)) {
      return // Don't save empty bills
    }

    try {
      // Convert frontend data to backend format
      const billData = {
        bill_number: data.invoiceNumber || undefined,
        business_name: data.businessName || undefined,
        business_address: data.businessAddress || undefined,
        customer_name: data.customerName || undefined,
        customer_phone: data.customerPhone || undefined,
        customer_address: data.customerAddress || undefined,
        notes: data.notes || undefined,
        discount_amount: data.discount || 0,
        discount_type: data.discountType || 'flat',
        items: data.items.map(item => ({
          product_id: item.productId || undefined,
          package_id: item.packageId || undefined,
          description: item.desc || undefined,
          sku: item.sku || undefined,
          quantity: item.qty || 0,
          unit_price: item.price / item.qty || 0, // Convert total to unit price
          tax_rate: item.tax || 0
        }))
      }

      await createBill(billData)
      console.log('Bill saved to backend successfully')
    } catch (error) {
      console.error('Failed to save bill to backend:', error)
      // Continue with local storage even if backend fails
    }
  }

  function serialize() {
    const rows = [...els.itemsBody.querySelectorAll('tr')]
    return {
      businessName: $('#businessName').value,
      businessAddress: $('#businessAddress').value,
      invoiceNumber: $('#invoiceNumber').value,
      invoiceDate: $('#invoiceDate').value,
      customerName: $('#customerName').value,
      customerPhone: $('#customerPhone').value,
      customerAddress: $('#customerAddress').value,
      notes: $('#notes').value,
      discount: parseFloat(els.discountInput.value) || 0,
      discountType: els.discountType.value,
      // derived values are not stored to avoid inconsistency
      items: rows.map((tr) => ({
        productId: tr.querySelector('.product')?.value || '',
        packageId: tr.querySelector('.package')?.value || '',
        desc: tr.querySelector('.desc').value,
        sku: tr.querySelector('.sku').value,
        qty: parseFloat(tr.querySelector('.qty').value) || 0,
        price: parseFloat(tr.querySelector('.price').value) || 0,
        tax: parseFloat(tr.querySelector('.tax').value) || 0,
      })),
    }
  }

  function restore() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY)
      if (!raw) return defaultSetup()
      const data = JSON.parse(raw)
      $('#businessName').value = data.businessName || ''
      $('#businessAddress').value = data.businessAddress || ''
      $('#invoiceNumber').value = data.invoiceNumber || ''
      $('#invoiceDate').value = data.invoiceDate || ''
      $('#customerName').value = data.customerName || ''
      $('#customerPhone').value = data.customerPhone || ''
      $('#customerAddress').value = data.customerAddress || ''
      $('#notes').value = data.notes || ''
      els.discountInput.value = data.discount ?? 0
      els.discountType.value = data.discountType || 'flat'
      els.itemsBody.innerHTML = ''
      ;(data.items || []).forEach(createRow)
      if ((data.items || []).length === 0) createRow()
      recalc()
    } catch (e) {
      defaultSetup()
    }
  }

  function defaultSetup() {
    els.invoiceDate.value = new Date().toISOString().slice(0, 10)
    els.itemsBody.innerHTML = ''
    createRow()
    recalc()
  }

  function newInvoice() {
    if (!confirm('Start a new bill? Current data will be cleared.')) return
    localStorage.removeItem(STORAGE_KEY)
    $('#invoiceNumber').value = ''
    $('#customerName').value = ''
    $('#customerPhone').value = ''
    $('#customerAddress').value = ''
    $('#notes').value = ''
    els.discountInput.value = 0
    els.discountType.value = 'flat'
    defaultSetup()
  }

  function onTableClick(e) {
    const btn = e.target.closest('button')
    if (!btn) return
    const tr = e.target.closest('tr')
    if (!tr) return
    tr.remove()
    if (els.itemsBody.children.length === 0) createRow()
    recalc()
  }

  function onTableInput(e) {
    // product change -> populate packages and autofill fields
    if (e.target.matches('select.product')) {
      const tr = e.target.closest('tr')
      const product = PRODUCT_CATALOG.find(p => p.id === e.target.value)
      const packageSelect = tr.querySelector('select.package')
      packageSelect.innerHTML = '<option value="">Select package</option>'
      if (product) {
        product.packages.forEach(pk => {
          const opt = document.createElement('option')
          opt.value = pk.id
          opt.textContent = pk.label
          packageSelect.appendChild(opt)
        })
        tr.querySelector('.desc').value = product.name
        tr.querySelector('.sku').value = product.sku
        tr.querySelector('.tax').value = product.tax
        // Auto-select first package and update price (unit × qty)
        if (product.packages.length > 0) {
          const first = product.packages[0]
          packageSelect.value = first.id
          const qty = parseFloat(tr.querySelector('.qty').value) || 1
          const unit = first.price
          tr.querySelector('.price').value = (unit * qty).toFixed(2)
          if (!tr.querySelector('.desc').value) tr.querySelector('.desc').value = `${product.name} - ${first.label}`
        }
      } else {
        tr.querySelector('.desc').value = ''
        tr.querySelector('.sku').value = ''
        tr.querySelector('.price').value = 0
      }
      recalc()
      return
    }
    // package change -> autofill price
    if (e.target.matches('select.package')) {
      const tr = e.target.closest('tr')
      const productId = tr.querySelector('select.product').value
      const product = PRODUCT_CATALOG.find(p => p.id === productId)
      const pk = product?.packages.find(x => x.id === e.target.value)
      if (pk) {
        const qty = parseFloat(tr.querySelector('.qty').value) || 1
        const unit = pk.price
        tr.querySelector('.price').value = (unit * qty).toFixed(2)
        if (!tr.querySelector('.desc').value) tr.querySelector('.desc').value = `${product.name} - ${pk.label}`
      }
      recalc()
      return
    }
    // quantity change -> recompute price as (unit × qty)
    if (e.target.matches('input.qty')) {
      const tr = e.target.closest('tr')
      const productId = tr.querySelector('select.product').value
      const product = PRODUCT_CATALOG.find(p => p.id === productId)
      const packageId = tr.querySelector('select.package').value
      const pk = product?.packages.find(x => x.id === packageId)
      const qty = parseFloat(tr.querySelector('.qty').value) || 0
      if (pk) {
        const unit = pk.price
        tr.querySelector('.price').value = (unit * qty).toFixed(2)
      }
      recalc()
      return
    }
    if (e.target.matches('input')) {
      recalc()
    }
  }

  // Events
  els.addItemBtn.addEventListener('click', () => { createRow(); recalc() })
  els.itemsBody.addEventListener('click', onTableClick)
  els.itemsBody.addEventListener('input', onTableInput)
  els.discountInput.addEventListener('input', recalc)
  els.discountType.addEventListener('change', recalc)
  els.newInvoiceBtn.addEventListener('click', newInvoice)
  els.printBtn.addEventListener('click', () => window.print())

  // Bill History Events
  els.billHistoryBtn.addEventListener('click', () => {
    els.billHistoryModal.style.display = 'block'
    loadBillHistory()
  })

  // Analytics Events
  els.analyticsBtn.addEventListener('click', () => {
    els.analyticsModal.style.display = 'block'
    loadAnalytics(currentAnalyticsPeriod)
  })

  els.closeAnalyticsBtn.addEventListener('click', () => {
    els.analyticsModal.style.display = 'none'
  })

  els.refreshAnalyticsBtn.addEventListener('click', () => {
    loadAnalytics(currentAnalyticsPeriod)
  })

  // Period selector buttons
  document.addEventListener('click', (e) => {
    if (e.target.matches('.period-btn')) {
      const period = e.target.dataset.period
      loadAnalytics(period)
    }
  })

  els.saveBillBtn.addEventListener('click', async () => {
    try {
      await saveBillToBackend()
      alert('Bill saved successfully!')
    } catch (error) {
      alert('Failed to save bill. Make sure backend is running.')
    }
  })

  els.closeHistoryBtn.addEventListener('click', () => {
    els.billHistoryModal.style.display = 'none'
  })

  els.closeDetailsBtn.addEventListener('click', () => {
    els.billDetailsModal.style.display = 'none'
  })

  els.refreshBillsBtn.addEventListener('click', loadBillHistory)

  els.searchBills.addEventListener('input', (e) => {
    filterBills(e.target.value)
  })

  // Customer Management Events
  els.customerSearch.addEventListener('input', handleCustomerSearch)
  els.saveCustomerBtn.addEventListener('click', saveNewCustomer)
  els.clearCustomerBtn.addEventListener('click', clearCustomer)

  // Hide customer results when clicking outside
  document.addEventListener('click', (e) => {
    if (!e.target.closest('.customer-search')) {
      els.customerResults.style.display = 'none'
    }
  })

  // Close modals when clicking outside
  window.addEventListener('click', (e) => {
    if (e.target === els.billHistoryModal) {
      els.billHistoryModal.style.display = 'none'
    }
    if (e.target === els.billDetailsModal) {
      els.billDetailsModal.style.display = 'none'
    }
    if (e.target === els.analyticsModal) {
      els.analyticsModal.style.display = 'none'
    }
  })

  // Make viewBillDetails global for onclick handlers
  window.viewBillDetails = viewBillDetails

  // Input changes outside table
  ;['businessName','businessAddress','invoiceNumber','invoiceDate','customerName','customerPhone','customerAddress','notes']
    .forEach(id => {
      const el = document.getElementById(id)
      el && el.addEventListener('input', persist)
      el && el.addEventListener('change', persist)
    })

  // Init
  restore()
})()


