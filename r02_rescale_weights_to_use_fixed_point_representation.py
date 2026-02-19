# coding: utf-8
__author__ = 'Roman Solovyev (ZFTurbo), IPPM RAS'


'''
This code try to find the minimum and maximum possible value on each layer and rescale weights to stay in [-1, 1] range.
'''


from a00_common_functions import *
from a01_model_low_weights_digit_detector import keras_model_low_weights_digit_detector
import glob
import os
import random

# Coefficient to make safe gap for found range to prevent overflow. Lower - less safe, higher - more rounding error.
GAP_COEFF = 1.1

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


def augment_single_image(img, class1):
    # Random rotate
    img_rotated = random_rotate(img.copy(), 10)

    # (Убран кроп – сразу используем img_rotated)
    sub_enlarge = img_rotated

    # Random intensity change
    rand_intensity = random.randint(-80, 80)
    sub_enlarge = sub_enlarge.astype(np.int16) + rand_intensity
    sub_enlarge[sub_enlarge < 0] = 0
    sub_enlarge[sub_enlarge > 255] = 255
    sub_intencity_change = sub_enlarge.astype(np.uint8)

    # Random noise
    sub_noize = add_random_noize(sub_intencity_change, random.uniform(0, 0.1))

    img = sub_noize.copy()
    return img


def prepare_imageset():
    # Загружаем все данные (train + test) из letters_dataset
    X_train, Y_train, X_test, Y_test = load_russian_letters_data(type='channel_last')
    
    # Добавляем столбец для фона (34-й класс)
    Y_train = np.concatenate((Y_train, np.zeros((Y_train.shape[0], 1))), axis=1)
    Y_test = np.concatenate((Y_test, np.zeros((Y_test.shape[0], 1))), axis=1)
    
    # Объединяем train и test
    X_data = np.concatenate((X_train, X_test), axis=0)
    Y_data = np.concatenate((Y_train, Y_test), axis=0)
    
    # Аугментируем каждое изображение
    for i in range(X_data.shape[0]):
        X_data[i, :, :, 0] = augment_single_image(X_data[i, :, :, 0], Y_data[i])
    
    # Нормализуем
    X_data = np.array(X_data, dtype=np.float32) / 256.0
    return X_data


def rescale_weights(model, layer_num, coeff):
    w = model.layers[layer_num].get_weights()
    model.layers[layer_num].set_weights(w / coeff)
    return model


# Current code only works if model has no bias in any layer!
def get_min_max_for_model(model):
    from keras.models import Model

    full_input = prepare_imageset()
    print('Input data to check: {}'.format(full_input.shape))

    reduction_koeffs = dict()
    for i in range(len(model.layers)):
        layer = model.layers[i]
        print(layer.name)
        w1 = layer.get_weights()
        if len(w1) > 0:
            submodel = Model(inputs=model.inputs, outputs=layer.output)
            print(submodel.summary())
            out = submodel.predict(full_input)
            # Ищем максимум среди выхода и весов. Веса не должны превышать 1.0 в том числе.
            red_coeff = GAP_COEFF*max(abs(out.min()), abs(out.max()), abs(w1[0].min()), abs(w1[0].max()))
            print('Shape for submodel: {} Min out value: {} Max out value: {}'.format(out.shape, out.min(), out.max()))
            print('Min weights value: {} Max weights value: {}'.format(w1[0].min(), w1[0].max()))
            print('Reduction koeff: {}'.format(red_coeff))
            model = rescale_weights(model, i, red_coeff)
            reduction_koeffs[i] = red_coeff
    print('Reduction koeffs: ', reduction_koeffs)
    return model, reduction_koeffs


if __name__ == '__main__':
    model = keras_model_low_weights_digit_detector()
    model.load_weights('weights/keras_model_low_weights_digit_detector.h5')
    model, reduction_koeffs = get_min_max_for_model(model)

    overall_reduction_rate = 1.0
    for i in sorted(reduction_koeffs.keys()):
        print('Layer {} reduction coeff: {}'.format(i, reduction_koeffs[i]))
        overall_reduction_rate *= reduction_koeffs[i]
    print('Overall reduction rate: {}'.format(overall_reduction_rate))

    output_model_file = 'weights/keras_model_low_weights_digit_detector_rescaled.h5'
    model.save(output_model_file)
    print('Fixed model weights saved in {} file'.format(output_model_file))
