$(function () {
  const csrf = $('meta[name="csrf-token"]').attr('content');
  $.ajaxSetup({ headers: { 'X-CSRFToken': csrf } });

  function showAlert(message, type = 'danger') {
    $('#alert-box').html($('<div>').addClass(`alert alert-${type}`).text(message));
  }

  function busy($button, value) {
    $button.prop('disabled', value);
    if (value) $button.data('label', $button.text()).text('Please wait...');
    else $button.text($button.data('label'));
  }

  $('#login-form').on('submit', function (event) {
    event.preventDefault();
    const $button = $(this).find('button[type="submit"]');
    busy($button, true);
    $.ajax({ url: '/login', method: 'POST', contentType: 'application/json', data: JSON.stringify({ email: $('#email').val(), password: $('#password').val() }) })
      .done(function (data) { window.location.href = data.redirect; })
      .fail(function (xhr) { showAlert((xhr.responseJSON && xhr.responseJSON.error) || 'Login failed'); })
      .always(function () { busy($button, false); });
  });

  $('#logout-button').on('click', function () {
    $.ajax({ url: '/logout', method: 'POST' }).done(function (data) { window.location.href = data.redirect; });
  });

  function loadLeaves() {
    if (!$('#leave-table').length) return;
    $('#loading').removeClass('d-none');
    $.get('/api/leaves', { status: $('#status-filter').val() || '' })
      .done(function (data) { renderLeaves(data.items || []); })
      .fail(function (xhr) {
        if (xhr.status === 401) window.location.href = '/login';
        else showAlert((xhr.responseJSON && xhr.responseJSON.error) || 'Unable to load requests');
      })
      .always(function () { $('#loading').addClass('d-none'); });
  }

  function renderLeaves(items) {
    const $tbody = $('#leave-table').empty();
    const counts = { Pending: 0, Approved: 0, Rejected: 0 };
    items.forEach(function (item) {
      counts[item.status] = (counts[item.status] || 0) + 1;
      const $row = $('<tr>');
      if (window.USER_ROLE === 'Admin') $row.append($('<td>').text(item.employee_name || ''));
      $row.append($('<td>').text(item.leave_type));
      $row.append($('<td>').text(`${item.start_date} to ${item.end_date}`));
      $row.append($('<td>').text(item.reason));
      $row.append($('<td>').append($('<span>').addClass('badge').text(item.status)));
      $row.append($('<td>').text(item.admin_comment || ''));

      const $actions = $('<td>').addClass('text-nowrap');
      if (window.USER_ROLE === 'Employee' && item.status === 'Pending') {
        $('<button>').addClass('btn btn-sm btn-outline-secondary me-1').text('Edit').on('click', function () { openEdit(item); }).appendTo($actions);
        $('<button>').addClass('btn btn-sm btn-outline-danger').text('Cancel').on('click', function () { cancelLeave(item.id); }).appendTo($actions);
      }
      if (window.USER_ROLE === 'Admin' && item.status === 'Pending') {
        $('<button>').addClass('btn btn-sm btn-success me-1').text('Approve').on('click', function () { decide(item.id, 'Approved'); }).appendTo($actions);
        $('<button>').addClass('btn btn-sm btn-danger').text('Reject').on('click', function () { decide(item.id, 'Rejected'); }).appendTo($actions);
      }
      $row.append($actions).appendTo($tbody);
    });
    $('#pending-count').text(counts.Pending || 0);
    $('#approved-count').text(counts.Approved || 0);
    $('#rejected-count').text(counts.Rejected || 0);
  }

  function openEdit(item) {
    $('#leave-modal-title').text('Edit leave request');
    $('#leave-id').val(item.id);
    $('#leave-type').val(item.leave_type);
    $('#start-date').val(item.start_date);
    $('#end-date').val(item.end_date);
    $('#reason').val(item.reason);
    bootstrap.Modal.getOrCreateInstance(document.getElementById('leave-modal')).show();
  }

  $('#leave-modal').on('hidden.bs.modal', function () { $('#leave-id').val(''); $('#leave-modal-title').text('New leave request'); $('#leave-form')[0].reset(); });

  $('#leave-form').on('submit', function (event) {
    event.preventDefault();
    const $button = $(this).find('button[type="submit"]');
    const id = $('#leave-id').val();
    const payload = { leave_type: $('#leave-type').val(), start_date: $('#start-date').val(), end_date: $('#end-date').val(), reason: $('#reason').val() };
    busy($button, true);
    $.ajax({ url: id ? `/api/leaves/${id}` : '/api/leaves', method: id ? 'PATCH' : 'POST', contentType: 'application/json', data: JSON.stringify(payload) })
      .done(function () { bootstrap.Modal.getInstance(document.getElementById('leave-modal')).hide(); showAlert(id ? 'Request updated' : 'Request submitted', 'success'); loadLeaves(); })
      .fail(function (xhr) { showAlert((xhr.responseJSON && xhr.responseJSON.error) || 'Unable to save request'); })
      .always(function () { busy($button, false); });
  });

  function cancelLeave(id) {
    if (!window.confirm('Cancel this leave request?')) return;
    $.ajax({ url: `/api/leaves/${id}`, method: 'DELETE' })
      .done(function () { showAlert('Request cancelled', 'success'); loadLeaves(); })
      .fail(function (xhr) { showAlert((xhr.responseJSON && xhr.responseJSON.error) || 'Unable to cancel request'); });
  }

  function decide(id, status) {
    $('#decision-id').val(id);
    $('#decision-status').val(status);
    $('#decision-comment').val('');
    $('#decision-submit').removeClass('btn-success btn-danger').addClass(status === 'Approved' ? 'btn-success' : 'btn-danger').text(status);
    bootstrap.Modal.getOrCreateInstance(document.getElementById('decision-modal')).show();
  }

  $('#decision-submit').on('click', function () {
    const id = $('#decision-id').val();
    const status = $('#decision-status').val();
    const comment = $('#decision-comment').val();
    busy($(this), true);
    $.ajax({ url: `/api/leaves/${id}/decision`, method: 'PATCH', contentType: 'application/json', data: JSON.stringify({ status, admin_comment: comment }) })
      .done(function () {
        bootstrap.Modal.getInstance(document.getElementById('decision-modal')).hide();
        showAlert(`Request ${status.toLowerCase()}`, 'success');
        loadLeaves();
      })
      .fail(function (xhr) { showAlert((xhr.responseJSON && xhr.responseJSON.error) || 'Unable to update request'); })
      .always(function () { busy($('#decision-submit'), false); });
  });

  $('#status-filter').on('change', loadLeaves);
  loadLeaves();
});
