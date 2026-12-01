/**
 * Contact Directory - Client Reactivity & API Bridge
 * Real dataset integration • Alphabetized directory • Slide-over Profile Drawer
 */

(function () {
  'use strict';

  // Application State
  const state = {
    contacts: [],
    stats: null,
    searchQuery: '',
    viewType: 'all', // 'all' or 'favorites'
    categoryFilter: 'all',
    cityFilter: 'all',
    alphabetFilter: 'ALL',
    sortBy: 'name_asc',
    viewMode: localStorage.getItem('contactdir_view_mode') || 'table',
    activeContactId: null,
    contactToDeleteId: null,
    fileToImport: null,
  };

  // Professional Solid Avatar Colors (Corporate, clean, non-AI)
  const AVATAR_COLORS = [
    '#2563eb', // Royal Blue
    '#0284c7', // Sky Blue
    '#059669', // Emerald
    '#475569', // Slate
    '#7c3aed', // Purple
    '#d97706', // Amber
    '#0891b2', // Cyan
    '#dc2626', // Red
  ];

  function getAvatarColor(name) {
    if (!name) return AVATAR_COLORS[0];
    let hash = 0;
    for (let i = 0; i < name.length; i++) {
      hash = name.charCodeAt(i) + ((hash << 5) - hash);
    }
    const idx = Math.abs(hash) % AVATAR_COLORS.length;
    return AVATAR_COLORS[idx];
  }

  function getInitials(contact) {
    if (contact.first_name && contact.last_name) {
      return (contact.first_name[0] + contact.last_name[0]).toUpperCase();
    }
    const name = contact.name || '';
    const parts = name.trim().split(/\s+/);
    if (parts.length >= 2) {
      return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
    }
    return name.slice(0, 2).toUpperCase() || '?';
  }

  // ==========================================
  // DOM Elements
  // ==========================================
  const searchInput = document.getElementById('searchInput');
  const clearSearchBtn = document.getElementById('clearSearchBtn');
  const sortSelect = document.getElementById('sortSelect');
  const alphabetBar = document.getElementById('alphabetBar');
  const cityChipsContainer = document.getElementById('cityChips');
  const categoryNav = document.getElementById('categoryNav');

  const directoryTableBody = document.getElementById('directoryTableBody');
  const tableContainer = document.getElementById('tableContainer');
  const cardsGridContainer = document.getElementById('cardsGridContainer');
  const emptyState = document.getElementById('emptyState');
  const emptyTitle = document.getElementById('emptyTitle');
  const emptySubtitle = document.getElementById('emptySubtitle');
  const emptyAddBtn = document.getElementById('emptyAddBtn');
  const resultsCountSummary = document.getElementById('resultsCountSummary');
  const activeFilterBadge = document.getElementById('activeFilterBadge');

  // Counts in sidebar
  const countAll = document.getElementById('countAll');
  const countFavorites = document.getElementById('countFavorites');

  // View switchers
  const viewTableBtn = document.getElementById('viewTableBtn');
  const viewCardsBtn = document.getElementById('viewCardsBtn');

  // Drawer Elements
  const profileDrawer = document.getElementById('profileDrawer');
  const closeDrawerBtn = document.getElementById('closeDrawerBtn');
  const closeDrawerBackdrop = document.getElementById('closeDrawerBackdrop');
  const drawerContactId = document.getElementById('drawerContactId');
  const drawerAvatar = document.getElementById('drawerAvatar');
  const drawerName = document.getElementById('drawerName');
  const drawerCategory = document.getElementById('drawerCategory');
  const drawerFavToggleBtn = document.getElementById('drawerFavToggleBtn');
  const drawerFavText = document.getElementById('drawerFavText');
  const drawerCallLink = document.getElementById('drawerCallLink');
  const drawerEmailLink = document.getElementById('drawerEmailLink');
  const drawerMapLink = document.getElementById('drawerMapLink');
  const drawerCopyBtn = document.getElementById('drawerCopyBtn');
  const drawerPhone = document.getElementById('drawerPhone');
  const drawerEmail = document.getElementById('drawerEmail');
  const drawerStreet = document.getElementById('drawerStreet');
  const drawerArea = document.getElementById('drawerArea');
  const drawerCity = document.getElementById('drawerCity');
  const drawerStatePin = document.getElementById('drawerStatePin');
  const drawerCountry = document.getElementById('drawerCountry');
  const drawerNotes = document.getElementById('drawerNotes');
  const drawerNotesGroup = document.getElementById('drawerNotesGroup');
  const drawerCreated = document.getElementById('drawerCreated');
  const drawerUpdated = document.getElementById('drawerUpdated');
  const drawerUpdatedWrap = document.getElementById('drawerUpdatedWrap');
  const drawerEditBtn = document.getElementById('drawerEditBtn');
  const drawerDeleteBtn = document.getElementById('drawerDeleteBtn');

  // Modals
  const contactFormModal = document.getElementById('contactFormModal');
  const modalTitle = document.getElementById('modalTitle');
  const contactForm = document.getElementById('contactForm');
  const formContactId = document.getElementById('formContactId');
  const formFirstName = document.getElementById('formFirstName');
  const formLastName = document.getElementById('formLastName');
  const formPhone = document.getElementById('formPhone');
  const formEmail = document.getElementById('formEmail');
  const formCategory = document.getElementById('formCategory');
  const formFavorite = document.getElementById('formFavorite');
  const formAddress = document.getElementById('formAddress');
  const formArea = document.getElementById('formArea');
  const formCity = document.getElementById('formCity');
  const formState = document.getElementById('formState');
  const formPincode = document.getElementById('formPincode');
  const formNotes = document.getElementById('formNotes');
  const firstNameError = document.getElementById('firstNameError');
  const phoneError = document.getElementById('phoneError');
  const emailError = document.getElementById('emailError');

  const deleteModal = document.getElementById('deleteModal');
  const deleteContactName = document.getElementById('deleteContactName');
  const confirmDeleteBtn = document.getElementById('confirmDeleteBtn');

  const importModal = document.getElementById('importModal');
  const dropzone = document.getElementById('dropzone');
  const importFileInput = document.getElementById('importFileInput');
  const selectedFileInfo = document.getElementById('selectedFileInfo');
  const selectedFileName = document.getElementById('selectedFileName');
  const removeSelectedFileBtn = document.getElementById('removeSelectedFileBtn');
  const confirmImportBtn = document.getElementById('confirmImportBtn');

  const exportBtn = document.getElementById('exportBtn');
  const exportMenu = document.getElementById('exportMenu');
  const openImportBtn = document.getElementById('openImportBtn');
  const openAddModalBtn = document.getElementById('openAddModalBtn');
  const toastContainer = document.getElementById('toastContainer');

  // ==========================================
  // Toast Feedback Helper
  // ==========================================
  function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    toastContainer.appendChild(toast);

    setTimeout(() => {
      toast.style.opacity = '0';
      toast.style.transform = 'translateY(8px)';
      toast.style.transition = 'all 0.25s ease';
      setTimeout(() => toast.remove(), 250);
    }, 3000);
  }

  function copyTextToClipboard(text, label = 'Information') {
    if (!text) return;
    navigator.clipboard.writeText(text).then(
      () => showToast(`Copied ${label} to clipboard!`, 'success'),
      () => showToast('Failed to copy', 'error')
    );
  }

  // ==========================================
  // API Calls
  // ==========================================
  async function fetchContacts() {
    try {
      const params = new URLSearchParams();
      if (state.searchQuery) params.append('q', state.searchQuery);

      if (state.viewType === 'favorites') {
        params.append('favorite', 'true');
      }

      if (state.categoryFilter && state.categoryFilter !== 'all') {
        params.append('category', state.categoryFilter);
      }

      if (state.cityFilter && state.cityFilter !== 'all') {
        params.append('city', state.cityFilter);
      }

      const [sortField, sortOrder] = state.sortBy.split('_');
      params.append('sort_by', sortField);
      params.append('sort_order', sortOrder);

      const res = await fetch(`/api/contacts?${params.toString()}`);
      const data = await res.json();
      if (data.success) {
        state.contacts = data.contacts;
        renderDirectory();
        fetchStats();
      }
    } catch (err) {
      console.error('Failed to load contacts:', err);
      showToast('Error loading contact list', 'error');
    }
  }

  async function fetchStats() {
    try {
      const res = await fetch('/api/stats');
      const data = await res.json();
      if (data.success && data.stats) {
        state.stats = data.stats;
        countAll.textContent = data.stats.total_contacts;
        countFavorites.textContent = data.stats.favorites_count;

        // Update category counts in sidebar
        const byCat = data.stats.by_category || {};
        for (const [catName, count] of Object.entries(byCat)) {
          const el = document.getElementById(`countCat_${catName}`);
          if (el) el.textContent = count;
        }
      }
    } catch (err) {
      console.error('Error fetching statistics:', err);
    }
  }

  async function handleToggleFavorite(id, e) {
    if (e) e.stopPropagation();
    try {
      const res = await fetch(`/api/contacts/${id}/favorite`, { method: 'POST' });
      const data = await res.json();
      if (data.success) {
        // Update local object
        const contact = state.contacts.find((c) => c.id === id);
        if (contact) {
          contact.favorite = data.contact.favorite;
        }
        renderDirectory();
        fetchStats();

        // Update drawer if open for this contact
        if (state.activeContactId === id) {
          updateDrawerFavoriteState(data.contact.favorite);
        }

        showToast(
          data.contact.favorite ? 'Added to favorites ⭐' : 'Removed from favorites',
          'info'
        );
      }
    } catch (err) {
      showToast('Could not update favorite status', 'error');
    }
  }

  function updateDrawerFavoriteState(isFav) {
    if (isFav) {
      drawerFavToggleBtn.classList.add('active');
      drawerFavText.textContent = 'Favorited';
    } else {
      drawerFavToggleBtn.classList.remove('active');
      drawerFavText.textContent = 'Add to Favorites';
    }
  }

  // ==========================================
  // Profile Drawer Display
  // ==========================================
  function openContactDrawer(contactId) {
    const contact = state.contacts.find((c) => c.id === contactId);
    if (!contact) return;

    state.activeContactId = contactId;

    drawerContactId.textContent = contact.id || 'C000';
    drawerName.textContent = contact.name || `${contact.first_name} ${contact.last_name}`.trim();
    drawerCategory.textContent = contact.category || 'Personal';
    drawerCategory.className = `category-badge cat-badge-${(contact.category || 'personal').toLowerCase()}`;

    // Avatar
    drawerAvatar.textContent = getInitials(contact);
    drawerAvatar.style.backgroundColor = getAvatarColor(contact.name);

    // Favorite state
    updateDrawerFavoriteState(Boolean(contact.favorite));

    // Actions links
    drawerCallLink.href = `tel:${encodeURIComponent(contact.phone || '')}`;
    drawerEmailLink.href = contact.email ? `mailto:${encodeURIComponent(contact.email)}` : '#';
    drawerEmailLink.style.opacity = contact.email ? '1' : '0.4';
    drawerEmailLink.style.pointerEvents = contact.email ? 'auto' : 'none';

    const fullAddr = contact.full_address || contact.address || contact.city || '';
    drawerMapLink.href = `https://maps.google.com/?q=${encodeURIComponent(fullAddr)}`;

    // Details info
    drawerPhone.textContent = contact.phone || '—';
    drawerEmail.textContent = contact.email || 'Not provided';
    drawerStreet.textContent = contact.address || '—';
    drawerArea.textContent = contact.area || '—';
    drawerCity.textContent = contact.city || '—';
    drawerStatePin.textContent = [contact.state, contact.pincode].filter(Boolean).join(' - ') || '—';
    drawerCountry.textContent = contact.country || 'India';

    if (contact.notes && contact.notes.trim()) {
      drawerNotes.textContent = contact.notes;
      drawerNotesGroup.style.display = 'flex';
    } else {
      drawerNotesGroup.style.display = 'none';
    }

    drawerCreated.textContent = contact.created_on || (contact.created_at ? contact.created_at.slice(0, 10) : '—');
    if (contact.updated_at && contact.updated_at !== contact.created_at) {
      drawerUpdated.textContent = contact.updated_at.slice(0, 10);
      drawerUpdatedWrap.style.display = 'inline';
    } else {
      drawerUpdatedWrap.style.display = 'none';
    }

    profileDrawer.style.display = 'flex';
  }

  function closeContactDrawer() {
    profileDrawer.style.display = 'none';
    state.activeContactId = null;
  }

  // ==========================================
  // Filtering & Rendering
  // ==========================================
  function getFilteredContacts() {
    let list = [...state.contacts];

    // Alphabetical jump filter
    if (state.alphabetFilter !== 'ALL') {
      list = list.filter((c) => {
        const firstLetter = (c.name[0] || c.first_name[0] || '').toUpperCase();
        return firstLetter === state.alphabetFilter;
      });
    }

    return list;
  }

  function renderDirectory() {
    const contacts = getFilteredContacts();

    // Summary description
    updateFilterBadge();

    if (contacts.length === 0) {
      tableContainer.style.display = 'none';
      cardsGridContainer.style.display = 'none';
      emptyState.style.display = 'flex';
      resultsCountSummary.textContent = 'No contacts found';

      if (state.searchQuery) {
        emptyTitle.textContent = `No contacts matching "${state.searchQuery}"`;
        emptySubtitle.textContent = 'Try searching with a different name, phone digits, city, or area.';
      } else if (state.viewType === 'favorites') {
        emptyTitle.textContent = 'No favorite contacts yet';
        emptySubtitle.textContent = 'Click the star icon on any contact to mark them as a favorite.';
      } else if (state.cityFilter !== 'all') {
        emptyTitle.textContent = `No contacts found in ${state.cityFilter}`;
        emptySubtitle.textContent = 'Select "All Cities" or add a new contact in this city.';
      } else if (state.categoryFilter !== 'all') {
        emptyTitle.textContent = `No contacts in "${state.categoryFilter}"`;
        emptySubtitle.textContent = 'Select another category or add a new contact.';
      } else {
        emptyTitle.textContent = 'No contacts in directory';
        emptySubtitle.textContent = 'Get started by creating your first contact entry.';
      }
      return;
    }

    emptyState.style.display = 'none';
    const s = contacts.length === 1 ? '' : 's';
    resultsCountSummary.textContent = `Showing ${contacts.length} contact${s}`;

    if (state.viewMode === 'table') {
      tableContainer.style.display = 'block';
      cardsGridContainer.style.display = 'none';
      renderTableRows(contacts);
    } else {
      tableContainer.style.display = 'none';
      cardsGridContainer.style.display = 'grid';
      renderCardsGrid(contacts);
    }
  }

  function updateFilterBadge() {
    const activeFilters = [];
    if (state.viewType === 'favorites') activeFilters.push('Favorites');
    if (state.categoryFilter !== 'all') activeFilters.push(`Category: ${state.categoryFilter}`);
    if (state.cityFilter !== 'all') activeFilters.push(`City: ${state.cityFilter}`);
    if (state.alphabetFilter !== 'ALL') activeFilters.push(`Starts with '${state.alphabetFilter}'`);

    if (activeFilters.length > 0) {
      activeFilterBadge.textContent = activeFilters.join(' • ');
      activeFilterBadge.style.display = 'inline-block';
    } else {
      activeFilterBadge.style.display = 'none';
    }
  }

  function renderTableRows(contacts) {
    directoryTableBody.innerHTML = '';
    contacts.forEach((contact) => {
      const tr = document.createElement('tr');
      const initials = getInitials(contact);
      const avatarBg = getAvatarColor(contact.name);
      const isFav = Boolean(contact.favorite);
      const categoryClass = `cat-badge-${(contact.category || 'personal').toLowerCase()}`;

      const locationParts = [contact.area, contact.city].filter(Boolean).join(', ');

      tr.innerHTML = `
        <td class="col-fav" onclick="event.stopPropagation()">
          <button class="star-btn ${isFav ? 'is-favorite' : ''}" 
                  title="${isFav ? 'Favorited' : 'Add to Favorites'}" 
                  onclick="window.ContactDir.toggleFav('${contact.id}', event)">
            <svg viewBox="0 0 24 24"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>
          </button>
        </td>
        <td class="col-name">
          <div class="table-user-cell">
            <div class="user-avatar" style="background-color: ${avatarBg}">${initials}</div>
            <span class="user-name">${escapeHtml(contact.name)}</span>
          </div>
        </td>
        <td class="col-phone" onclick="event.stopPropagation()">
          <a href="tel:${encodeURIComponent(contact.phone)}" class="table-phone-link" title="Call ${escapeHtml(contact.phone)}">
            ${escapeHtml(contact.phone)}
          </a>
        </td>
        <td class="col-email">
          ${contact.email ? `<span title="${escapeHtml(contact.email)}">${escapeHtml(contact.email)}</span>` : '<span style="color:var(--text-muted)">—</span>'}
        </td>
        <td class="col-location">
          <span class="location-cell-text">
            ${contact.city ? `<span class="location-city">${escapeHtml(contact.city)}</span>` : ''}
            ${contact.area ? ` <span style="color:var(--text-muted)">(${escapeHtml(contact.area)})</span>` : ''}
            ${!contact.city && !contact.area ? '<span style="color:var(--text-muted)">—</span>' : ''}
          </span>
        </td>
        <td class="col-category">
          <span class="category-badge ${categoryClass}">${escapeHtml(contact.category || 'Personal')}</span>
        </td>
        <td class="col-actions" onclick="event.stopPropagation()">
          <div class="table-action-btns">
            <button class="table-btn" onclick="window.ContactDir.openEdit('${contact.id}')" title="Edit Contact">Edit</button>
            <button class="table-btn delete-btn" onclick="window.ContactDir.openDelete('${contact.id}')" title="Delete Contact">Delete</button>
          </div>
        </td>
      `;

      // Clicking any row opens drawer
      tr.addEventListener('click', () => openContactDrawer(contact.id));
      directoryTableBody.appendChild(tr);
    });
  }

  function renderCardsGrid(contacts) {
    cardsGridContainer.innerHTML = '';
    contacts.forEach((contact) => {
      const card = document.createElement('div');
      card.className = 'contact-card-box';
      const initials = getInitials(contact);
      const avatarBg = getAvatarColor(contact.name);
      const isFav = Boolean(contact.favorite);
      const categoryClass = `cat-badge-${(contact.category || 'personal').toLowerCase()}`;

      card.innerHTML = `
        <div class="card-top-row">
          <div class="card-user-info">
            <div class="user-avatar" style="background-color: ${avatarBg}">${initials}</div>
            <div>
              <div class="card-name-title">${escapeHtml(contact.name)}</div>
              <span class="category-badge ${categoryClass}">${escapeHtml(contact.category || 'Personal')}</span>
            </div>
          </div>
          <button class="star-btn ${isFav ? 'is-favorite' : ''}" 
                  onclick="window.ContactDir.toggleFav('${contact.id}', event)">
            <svg viewBox="0 0 24 24"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>
          </button>
        </div>

        <div class="card-details-list">
          <div class="card-detail-item">
            <svg class="card-detail-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"></path>
            </svg>
            <strong style="color:var(--text-main)">${escapeHtml(contact.phone)}</strong>
          </div>
          ${contact.email ? `
          <div class="card-detail-item">
            <svg class="card-detail-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"></path>
              <polyline points="22,6 12,13 2,6"></polyline>
            </svg>
            <span>${escapeHtml(contact.email)}</span>
          </div>` : ''}
          ${(contact.city || contact.area) ? `
          <div class="card-detail-item">
            <svg class="card-detail-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path>
              <circle cx="12" cy="10" r="3"></circle>
            </svg>
            <span>${escapeHtml([contact.area, contact.city].filter(Boolean).join(', '))}</span>
          </div>` : ''}
        </div>

        <div class="table-action-btns" onclick="event.stopPropagation()">
          <button class="table-btn" onclick="window.ContactDir.openEdit('${contact.id}')">Edit</button>
          <button class="table-btn delete-btn" onclick="window.ContactDir.openDelete('${contact.id}')">Delete</button>
        </div>
      `;

      card.addEventListener('click', () => openContactDrawer(contact.id));
      cardsGridContainer.appendChild(card);
    });
  }

  // ==========================================
  // Form & Modals (Add / Edit / Delete)
  // ==========================================
  function openAddModal() {
    modalTitle.textContent = 'Add New Contact';
    formContactId.value = '';
    contactForm.reset();
    formCategory.value = 'Personal';
    firstNameError.textContent = '';
    phoneError.textContent = '';
    emailError.textContent = '';
    contactFormModal.style.display = 'flex';
    formFirstName.focus();
  }

  function openEditModal(id) {
    const contact = state.contacts.find((c) => c.id === id);
    if (!contact) return;

    modalTitle.textContent = 'Edit Contact';
    formContactId.value = contact.id;
    formFirstName.value = contact.first_name || '';
    formLastName.value = contact.last_name || '';
    formPhone.value = contact.phone || '';
    formEmail.value = contact.email || '';
    formCategory.value = contact.category || 'Personal';
    formFavorite.checked = Boolean(contact.favorite);
    formAddress.value = contact.address || '';
    formArea.value = contact.area || '';
    formCity.value = contact.city || '';
    formState.value = contact.state || '';
    formPincode.value = contact.pincode || '';
    formNotes.value = contact.notes || '';

    firstNameError.textContent = '';
    phoneError.textContent = '';
    emailError.textContent = '';

    contactFormModal.style.display = 'flex';
    formFirstName.focus();
  }

  function closeFormModal() {
    contactFormModal.style.display = 'none';
  }

  async function saveContact(e) {
    e.preventDefault();
    firstNameError.textContent = '';
    phoneError.textContent = '';
    emailError.textContent = '';

    const firstName = formFirstName.value.trim();
    const lastName = formLastName.value.trim();
    const phone = formPhone.value.trim();
    const email = formEmail.value.trim();
    const category = formCategory.value;
    const favorite = formFavorite.checked;
    const address = formAddress.value.trim();
    const area = formArea.value.trim();
    const city = formCity.value.trim();
    const stateVal = formState.value.trim();
    const pincode = formPincode.value.trim();
    const notes = formNotes.value.trim();
    const contactId = formContactId.value;

    let hasError = false;
    if (!firstName) {
      firstNameError.textContent = 'First name is required';
      hasError = true;
    }

    const digitsOnly = phone.replace(/\D/g, '');
    if (!phone || digitsOnly.length < 7) {
      phoneError.textContent = 'Valid phone number with at least 7 digits is required';
      hasError = true;
    }

    if (email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      emailError.textContent = 'Enter a valid email address';
      hasError = true;
    }

    if (hasError) return;

    const payload = {
      first_name: firstName,
      last_name: lastName,
      name: `${firstName} ${lastName}`.trim(),
      phone,
      email,
      category,
      favorite,
      address,
      area,
      city,
      state: stateVal,
      pincode,
      country: 'India',
      notes,
    };

    const isEdit = Boolean(contactId);
    const url = isEdit ? `/api/contacts/${contactId}` : '/api/contacts';
    const method = isEdit ? 'PUT' : 'POST';

    try {
      const res = await fetch(url, {
        method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (data.success) {
        closeFormModal();
        showToast(isEdit ? 'Contact updated successfully' : 'Contact created successfully', 'success');
        fetchContacts();
        if (isEdit && state.activeContactId === contactId) {
          openContactDrawer(contactId);
        }
      } else {
        showToast(data.error || 'Failed to save contact', 'error');
      }
    } catch (err) {
      showToast('Network error while saving contact', 'error');
    }
  }

  function openDeleteModal(id) {
    const contact = state.contacts.find((c) => c.id === id);
    if (!contact) return;
    state.contactToDeleteId = id;
    deleteContactName.textContent = `"${contact.name}" (${contact.phone})`;
    deleteModal.style.display = 'flex';
  }

  function closeDeleteModal() {
    deleteModal.style.display = 'none';
    state.contactToDeleteId = null;
  }

  async function executeDelete() {
    if (!state.contactToDeleteId) return;
    try {
      const res = await fetch(`/api/contacts/${state.contactToDeleteId}`, {
        method: 'DELETE',
      });
      const data = await res.json();
      if (data.success) {
        showToast('Contact deleted successfully', 'success');
        closeDeleteModal();
        if (state.activeContactId === state.contactToDeleteId) {
          closeContactDrawer();
        }
        fetchContacts();
      } else {
        showToast(data.error || 'Failed to delete contact', 'error');
      }
    } catch (err) {
      showToast('Error removing contact', 'error');
    }
  }

  // ==========================================
  // File Import Handling
  // ==========================================
  function openImportModal() {
    state.fileToImport = null;
    selectedFileInfo.style.display = 'none';
    confirmImportBtn.disabled = true;
    importFileInput.value = '';
    importModal.style.display = 'flex';
  }

  function closeImportModal() {
    importModal.style.display = 'none';
  }

  function handleFilePicked(file) {
    if (!file) return;
    const name = file.name.toLowerCase();
    if (!name.endsWith('.csv') && !name.endsWith('.json')) {
      showToast('Please select a valid CSV or JSON file', 'error');
      return;
    }
    state.fileToImport = file;
    selectedFileName.textContent = `${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
    selectedFileInfo.style.display = 'flex';
    confirmImportBtn.disabled = false;
  }

  async function executeImport() {
    if (!state.fileToImport) return;
    confirmImportBtn.disabled = true;
    confirmImportBtn.textContent = 'Importing...';

    const formData = new FormData();
    formData.append('file', state.fileToImport);

    try {
      const res = await fetch('/api/import', { method: 'POST', body: formData });
      const data = await res.json();
      if (data.success) {
        showToast(`Successfully imported ${data.imported_count} contacts!`, 'success');
        closeImportModal();
        fetchContacts();
      } else {
        showToast(data.error || 'Import failed', 'error');
      }
    } catch (err) {
      showToast('Network error during file upload', 'error');
    } finally {
      confirmImportBtn.disabled = false;
      confirmImportBtn.textContent = 'Upload & Import';
    }
  }

  // ==========================================
  // View Format Switch (Table vs Cards)
  // ==========================================
  function setViewFormat(mode) {
    state.viewMode = mode;
    localStorage.setItem('contactdir_view_mode', mode);
    if (mode === 'table') {
      viewTableBtn.classList.add('active');
      viewCardsBtn.classList.remove('active');
    } else {
      viewCardsBtn.classList.add('active');
      viewTableBtn.classList.remove('active');
    }
    renderDirectory();
  }

  function escapeHtml(str) {
    if (!str) return '';
    return str
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  // ==========================================
  // Event Initializations
  // ==========================================
  function initEvents() {
    // Instant search input
    let searchTimer = null;
    searchInput.addEventListener('input', (e) => {
      const val = e.target.value.trim();
      clearSearchBtn.style.display = val ? 'block' : 'none';
      clearTimeout(searchTimer);
      searchTimer = setTimeout(() => {
        state.searchQuery = val;
        fetchContacts();
      }, 150);
    });

    clearSearchBtn.addEventListener('click', () => {
      searchInput.value = '';
      clearSearchBtn.style.display = 'none';
      state.searchQuery = '';
      fetchContacts();
      searchInput.focus();
    });

    // Sidebar Views ('all', 'favorites')
    document.querySelectorAll('.sidebar-nav .nav-item[data-view-type]').forEach((btn) => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.sidebar-nav .nav-item').forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
        state.viewType = btn.getAttribute('data-view-type');
        state.categoryFilter = 'all';
        fetchContacts();
      });
    });

    // Sidebar Categories
    categoryNav.addEventListener('click', (e) => {
      const btn = e.target.closest('.nav-item[data-category]');
      if (!btn) return;
      document.querySelectorAll('.sidebar-nav .nav-item').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      state.categoryFilter = btn.getAttribute('data-category');
      state.viewType = 'all';
      fetchContacts();
    });

    // City Filter Chips
    cityChipsContainer.addEventListener('click', (e) => {
      const chip = e.target.closest('.city-chip');
      if (!chip) return;
      cityChipsContainer.querySelectorAll('.city-chip').forEach((c) => c.classList.remove('active'));
      chip.classList.add('active');
      state.cityFilter = chip.getAttribute('data-city');
      fetchContacts();
    });

    // Alphabetical jump bar
    alphabetBar.addEventListener('click', (e) => {
      const btn = e.target.closest('.alpha-btn');
      if (!btn) return;
      alphabetBar.querySelectorAll('.alpha-btn').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      state.alphabetFilter = btn.getAttribute('data-letter');
      renderDirectory();
    });

    // Sort selector
    sortSelect.addEventListener('change', (e) => {
      state.sortBy = e.target.value;
      fetchContacts();
    });

    // View switch buttons
    viewTableBtn.addEventListener('click', () => setViewFormat('table'));
    viewCardsBtn.addEventListener('click', () => setViewFormat('cards'));

    // Export dropdown
    exportBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      exportBtn.parentElement.classList.toggle('open');
    });
    document.addEventListener('click', () => {
      document.querySelectorAll('.dropdown.open').forEach((d) => d.classList.remove('open'));
    });

    // Drawer events
    closeDrawerBtn.addEventListener('click', closeContactDrawer);
    closeDrawerBackdrop.addEventListener('click', closeContactDrawer);
    drawerFavToggleBtn.addEventListener('click', () => {
      if (state.activeContactId) handleToggleFavorite(state.activeContactId);
    });
    document.getElementById('copyPhoneBtn').addEventListener('click', () => {
      copyTextToClipboard(drawerPhone.textContent, 'Phone number');
    });
    document.getElementById('copyEmailBtn').addEventListener('click', () => {
      copyTextToClipboard(drawerEmail.textContent, 'Email address');
    });
    drawerCopyBtn.addEventListener('click', () => {
      const contact = state.contacts.find((c) => c.id === state.activeContactId);
      if (contact) {
        const text = `${contact.name}\nPhone: ${contact.phone}\nEmail: ${contact.email || 'N/A'}\nAddress: ${contact.full_address || 'N/A'}`;
        copyTextToClipboard(text, 'Contact details');
      }
    });
    drawerEditBtn.addEventListener('click', () => {
      if (state.activeContactId) openEditModal(state.activeContactId);
    });
    drawerDeleteBtn.addEventListener('click', () => {
      if (state.activeContactId) openDeleteModal(state.activeContactId);
    });

    // Modal controls
    openAddModalBtn.addEventListener('click', openAddModal);
    emptyAddBtn.addEventListener('click', openAddModal);
    document.getElementById('closeFormModalBtn').addEventListener('click', closeFormModal);
    document.getElementById('cancelFormModalBtn').addEventListener('click', closeFormModal);
    contactForm.addEventListener('submit', saveContact);

    document.getElementById('closeDeleteModalBtn').addEventListener('click', closeDeleteModal);
    document.getElementById('cancelDeleteModalBtn').addEventListener('click', closeDeleteModal);
    confirmDeleteBtn.addEventListener('click', executeDelete);

    // Import modal
    openImportBtn.addEventListener('click', openImportModal);
    document.getElementById('closeImportModalBtn').addEventListener('click', closeImportModal);
    document.getElementById('cancelImportModalBtn').addEventListener('click', closeImportModal);
    dropzone.addEventListener('click', () => importFileInput.click());
    importFileInput.addEventListener('change', (e) => {
      if (e.target.files.length > 0) handleFilePicked(e.target.files[0]);
    });
    dropzone.addEventListener('dragover', (e) => {
      e.preventDefault();
      dropzone.classList.add('drag-over');
    });
    dropzone.addEventListener('dragleave', () => dropzone.classList.remove('drag-over'));
    dropzone.addEventListener('drop', (e) => {
      e.preventDefault();
      dropzone.classList.remove('drag-over');
      if (e.dataTransfer.files.length > 0) handleFilePicked(e.dataTransfer.files[0]);
    });
    removeSelectedFileBtn.addEventListener('click', () => {
      state.fileToImport = null;
      selectedFileInfo.style.display = 'none';
      confirmImportBtn.disabled = true;
      importFileInput.value = '';
    });
    confirmImportBtn.addEventListener('click', executeImport);

    // Keyboard shortcuts ('/' to search, 'Escape' to dismiss)
    window.addEventListener('keydown', (e) => {
      if (e.key === '/' && document.activeElement !== searchInput) {
        if (!['INPUT', 'TEXTAREA'].includes(document.activeElement.tagName)) {
          e.preventDefault();
          searchInput.focus();
        }
      } else if (e.key === 'Escape') {
        closeContactDrawer();
        closeFormModal();
        closeDeleteModal();
        closeImportModal();
        document.querySelectorAll('.dropdown.open').forEach((d) => d.classList.remove('open'));
      }
    });

    // Modal backdrop clicks
    [contactFormModal, deleteModal, importModal].forEach((modal) => {
      modal.addEventListener('click', (e) => {
        if (e.target === modal) {
          closeFormModal();
          closeDeleteModal();
          closeImportModal();
        }
      });
    });
  }

  // Global namespace for inline calls
  window.ContactDir = {
    openEdit: openEditModal,
    openDelete: openDeleteModal,
    toggleFav: handleToggleFavorite,
  };

  // Bootstrapping
  function init() {
    setViewFormat(state.viewMode);
    initEvents();
    fetchContacts();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
