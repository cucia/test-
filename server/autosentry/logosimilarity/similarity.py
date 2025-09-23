# similarity.py
def compare_features(ref_features, test_features):
    """
    Compare two image hashes and return similarity score (0 to 1).
    """
    if ref_features is None or test_features is None:
        return 0.0
    
    # hamming distance between hashes
    distance = ref_features - test_features
    max_bits = len(ref_features.hash) ** 2  # total bits in hash
    similarity = 1 - (distance / max_bits)
    return similarity
