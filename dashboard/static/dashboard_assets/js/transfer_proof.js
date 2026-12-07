$(document).ready(function() {
    // Click event handler for each transfer_proof_image element
    $('.transfer_proof_image').on('click', function(e) {
        e.stopPropagation(); // Prevent the click from propagating to document

        // Remove "active" class from all other transfer_proof_image elements
        $('.transfer_proof_image').not(this).removeClass('active');

        // Toggle the "active" class for the clicked element
        $(this).toggleClass('active');
    });

    // Click event handler for the document (outside of any transfer_proof_image element)
    $(document).on('click', function(e) {
        // Remove "active" class from all transfer_proof_image elements
        $('.transfer_proof_image').removeClass('active');
    });
});
