$(document).ready(function() {
    const $transferProof = $('.transfer_proof_image');

    // Function to add the "active" class
    function addActiveClass() {
        $transferProof.addClass('active');
    }

    // Function to remove the "active" class
    function removeActiveClass() {
        $transferProof.removeClass('active');
    }

    // Click event handler for the transfer_proof element
    $transferProof.on('click', function(e) {
        e.stopPropagation(); // Prevent the click from propagating to document

        if (!$transferProof.hasClass('active')) {
            addActiveClass();
        } else {
            removeActiveClass();
        }
    });

    // Click event handler for the document (outside of the transfer_proof element)
    $(document).on('click', function(e) {
        if (!$transferProof.is(e.target) && !$transferProof.has(e.target).length) {
            removeActiveClass();
        }
    });
});
