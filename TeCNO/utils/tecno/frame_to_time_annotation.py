from pathlib import Path
import os
import pandas as pd
import numpy as np


def centiseconds_to_time_string(centiseconds):
    hours = centiseconds // 360000  # 1 hour = 360000 centiseconds
    centiseconds %= 360000

    minutes = centiseconds // 6000  # 1 minute = 6000 centiseconds
    centiseconds %= 6000

    seconds = centiseconds // 100  # 1 second = 100 centiseconds
    centiseconds %= 100

    time_string = "{:02d}:{:02d}:{:02d}.{:02d}".format(hours, minutes, seconds, centiseconds)
    return time_string


if __name__ == '__main__':
    annot_tool_path = '/Users/gourdin.b/Documents/Studium/TUM/CS/dataset/tool_annotations copy'
    new_annot_tool_path = '/Users/gourdin.b/Documents/Studium/TUM/CS/dataset/tool_annotations'
    video_list = os.listdir(annot_tool_path)
    for file in video_list:
        labels_path = os.path.join(annot_tool_path, file)
        labels = pd.read_csv(labels_path, sep='\t')
        length = len(labels)
        new_labels = pd.DataFrame(columns=['Frame', 'Phase'])
        for k in range(length - 2):
            first_frame = labels[k]["Frame"]
            last_frame = labels[k + 1]["Frame"]
            phase = labels[k]["Phase"]
            frames = last_frame - first_frame
            new_list = []
            for a in range(first_frame, last_frame):
                new_list.append(centiseconds_to_time_string(a * 4))
            frames_array = np.array(new_list)
            phases_array = np.full(shape=frames, fill_value=phase)
            entire_array = np.array(frames_array, phases_array)
            new_dataframe = pd.DataFrame(entire_array, columns=['Frame', 'Phase'])
            new_labels = pd.concat([new_labels, new_dataframe])

        first_frame = labels[length - 2]["Frame"]
        last_frame = labels[length - 1]["Frame"]
        phase = labels[length - 2]["Phase"]
        frames = last_frame - first_frame + 1
        new_list = []
        for a in range(first_frame, last_frame + 1):
            new_list.append(centiseconds_to_time_string(a * 4))
        frames_array = np.array(new_list)
        phases_array = np.full(shape=frames, fill_value=phase)
        entire_array = np.array(frames_array, phases_array)
        new_dataframe = pd.DataFrame(entire_array, columns=['Frame', 'Phase'])
        new_labels = pd.concat([new_labels, new_dataframe])

        new_labels_path = os.path.join(new_annot_tool_path, file)
        new_labels.to_csv(new_labels_path)
