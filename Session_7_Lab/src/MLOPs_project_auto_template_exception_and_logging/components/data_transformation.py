from sklearn.preprocessing import StandardScaler


def make_transformer():
    # Leave fitting to the pipeline so only training rows set the scale.
    return StandardScaler()
