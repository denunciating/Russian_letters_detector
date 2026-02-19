# coding: utf-8
__author__ = 'Roman Solovyev (ZFTurbo), IPPM RAS'


from a00_common_functions import *
from a02_generate_random_non_number import generate_random_non_number
from a01_model_low_weights_digit_detector import keras_model_low_weights_digit_detector
import glob
import os
import random


gpu_use = 0
os.environ["KERAS_BACKEND"] = "tensorflow"
os.environ["CUDA_VISIBLE_DEVICES"] = "{}".format(gpu_use)


def random_rotate(image, max_angle):
    cols = image.shape[1]
    rows = image.shape[0]

    angle = random.uniform(-max_angle, max_angle)
    M = cv2.getRotationMatrix2D((cols // 2, rows // 2), angle, 1)
    dst = cv2.warpAffine(image, M, (cols, rows), borderMode=cv2.BORDER_REFLECT)
    return dst


def add_random_noize(image, prob):
    for i in range(image.shape[0]):
        for j in range(image.shape[1]):
            if random.uniform(0, 1) < prob:
                image[i, j] = random.randint(0, 255)
    return image



def batch_generator_train(X_train, Y_train, batch_size, type='train'):

    while True:
        batch_indexes = np.random.choice(X_train.shape[0], batch_size, replace=False)
        batch_images = X_train[batch_indexes].copy()
        batch_classes = Y_train[batch_indexes].copy()

        # replace some images with background one (class 10)
        for i in np.random.choice(list(range(batch_size)), batch_size // 33, replace=False):
            batch_images[i, :, :, 0] = generate_random_non_number()
            batch_classes[i, :] = 0
            batch_classes[i, 33] = 1

        for i in range(batch_images.shape[0]):
            # Random rotate
            img_rotated = random_rotate(batch_images[i, :, :, 0].copy(), 10)

            sub_enlarge = img_rotated

            # Random intensity change
            rand_intensity = random.randint(-80, 80)
            sub_enlarge = sub_enlarge.astype(np.int16) + rand_intensity
            sub_enlarge[sub_enlarge < 0] = 0
            sub_enlarge[sub_enlarge > 255] = 255
            sub_intencity_change = sub_enlarge.astype(np.uint8)

            # Random noize
            sub_noize = add_random_noize(sub_intencity_change, random.uniform(0, 0.1))

            batch_images[i, :, :, 0] = sub_noize.copy()

        batch_images /= 256.
        yield batch_images, batch_classes


def evaluate_generator_train(X_test, Y_test, batch_size):
    number_of_batches = X_test.shape[0] // batch_size

    i = 0
    while 1:
        if i >= number_of_batches:
            print('Current {}'.format(i))
            batch_images = X_test[-batch_size:]
            batch_classes = Y_test[-batch_size:]
        else:
            batch_images = X_test[i*batch_size:(i+1)*batch_size]
            batch_classes = Y_test[i*batch_size:(i+1)*batch_size]

        batch_images /= 256.
        i += 1
        yield batch_images, batch_classes


if __name__ == '__main__':
    model = keras_model_low_weights_digit_detector()
    continue_training = 0
    final_model_path = os.path.join('weights', 'keras_model_low_weights_digit_detector.h5')
    cache_model_path = os.path.join('weights', 'keras_model_low_weights_digit_detector_cache.h5')
    
    os.makedirs('weights', exist_ok=True)
    
    # Загружаем данные
    X_train, Y_train, X_test, Y_test = load_russian_letters_data(type='channel_last')
    
    Y_train = np.concatenate((Y_train, np.zeros((Y_train.shape[0], 1))), axis=1)
    Y_test = np.concatenate((Y_test, np.zeros((Y_test.shape[0], 1))), axis=1)
    
    batch_size = 50
    optimizer = 'Adam'
    learning_rate = 0.001
    
    # Компилируем модель (один раз, до условия)
    from keras.optimizers import SGD, Adam
    from keras.callbacks import EarlyStopping, ModelCheckpoint

    if optimizer == 'SGD':
        optim = SGD(learning_rate=learning_rate, decay=1e-6, momentum=0.9, nesterov=True)
    else:
        optim = Adam(learning_rate=learning_rate)
    model.compile(optimizer=optim, loss='categorical_crossentropy', metrics=['accuracy'])
    
    if not os.path.isfile(final_model_path) or continue_training == 1:
        
        if continue_training == 1:
            print('Continue training. Loading weights from: {}'.format(cache_model_path))
            model.load_weights(cache_model_path)
        
        patience = 30
        print('Weights not found on path: {}. Start training from beginning...'.format(final_model_path))
        callbacks = [
            EarlyStopping(monitor='val_loss', patience=patience, verbose=0),
            ModelCheckpoint(cache_model_path, monitor='val_loss', save_best_only=True, verbose=0),
        ]
        
        history = model.fit(
            batch_generator_train(X_train, Y_train, batch_size, 'train'),
            epochs=300,
            steps_per_epoch=200,
            validation_data=batch_generator_train(X_test, Y_test, batch_size, 'valid'),
            validation_steps=200,
            verbose=2,
            callbacks=callbacks
        )
        
        save_history(history, final_model_path.replace('.h5', ''), columns=('accuracy', 'val_accuracy'))
        
        model.load_weights(cache_model_path)
        model.save(final_model_path)
    else:
        print('Skip training and load weights from {}'.format(final_model_path))
        model.load_weights(final_model_path)
    
    # Оценка на тестовых данных (теперь модель скомпилирована)
    score = model.evaluate(
        evaluate_generator_train(X_test, Y_test, batch_size),
        steps=X_test.shape[0] // batch_size
    )
    print('Test score:', score[0])
    print('Test accuracy:', score[1])