import csv
import os
import math


def multiply_time(time_string, multiplier):
    # Split the time string into hours, minutes, seconds, and centiseconds
    hours, minutes, seconds_with_centiseconds = time_string.split(':')
    seconds, centiseconds = map(int, seconds_with_centiseconds.split('.'))

    # Calculate the total time in centiseconds
    total_centiseconds = int(hours) * 360000 + int(minutes) * 6000 + seconds * 100 + centiseconds

    # Perform the multiplication
    multiplied_time = total_centiseconds * multiplier

    # Extract the components from the multiplied time
    multiplied_hours, remaining = divmod(multiplied_time, 360000)
    multiplied_minutes, remaining = divmod(remaining, 6000)
    multiplied_seconds, multiplied_centiseconds = divmod(remaining, 100)

    # Format the multiplied time as a string in the same format
    multiplied_time_string = "{:02d}:{:02d}:{:02d}.{:02d}".format(
        multiplied_hours,
        multiplied_minutes,
        multiplied_seconds,
        multiplied_centiseconds
    )

    return multiplied_time_string


def read_file(path):
    with open(path) as csvfile:
        labelfile = csv.reader(csvfile, delimiter=' ')
        data = []
        for row in labelfile:
            row_array = []
            for entry in row:
                row_array.append(entry)
            data.append(row_array)
    return data


def transform_rate(data, rate):
    first_entry = data[0][1]
    new_data = [[0, first_entry]]
    last_row = [0, 0]
    for row in data:
        entry = row[1]
        if entry != first_entry:
            frame = int(row[0])
            new_frame = round(frame * rate)
            new_data.append([new_frame, entry])
            first_entry = entry
        last_row = row
    last_frame = math.trunc(int(last_row[0]) * rate)
    return new_data, last_frame


def write_annotation(data, last_frame, time_string, new_path):
    with open(new_path, 'w') as f:
        f.write('Frame' + ' ' + 'Phase')
        f.write('\n')
        for k in range(len(data) - 1):
            for i in range(data[k][0] + 1, data[k + 1][0]):
                time = multiply_time(time_string, i)
                f.write(time + ' ' + data[k][1])
                f.write('\n')
        k = len(data) - 1
        last_start = data[k][0]
        last_end = multiply_time(time_string, last_frame)
        i = last_start
        while True:
            time = multiply_time(time_string, i)
            f.write(time + ' ' + data[k][1])
            f.write('\n')
            if time == last_end:
                break
            i += 1


def main(path, annotation_fps, new_annotation_fps, time_string):
    rate = new_annotation_fps / annotation_fps
    data = read_file(path)
    data, last_frame = transform_rate(data, rate)
    file_name = path.split('/')[-1].split('.')[0]
    new_file_name = file_name + '-timestamp.txt'
    path_to_dir = "/".join(path.split('/')[:-1])
    new_path = os.path.join(path_to_dir, new_file_name)
    write_annotation(data, last_frame, time_string, new_path)


if __name__ == '__main__':
    path = '/Users/gourdin.b/Documents/Studium/TUM/CS/dataset/tool_annotations_csv/Peeling11h40m.mp4_labels.csv'
    annotation_fps = 30
    new_annotation_fps = 25
    time_string = '00:00:00.04'
    main(path, annotation_fps, new_annotation_fps, time_string)
