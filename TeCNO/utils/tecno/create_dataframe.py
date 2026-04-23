import pandas as pd
from pathlib import Path
from tqdm import tqdm
import numpy as np
import os


def write_pkl(root_dir):
    print("writing_pkl...")
    root_dir = Path(root_dir)
    img_base_path = root_dir / "cholec_split_250px_25fps"
    annot_timephase_path = root_dir / "tool_annotations"
    out_path = root_dir / "dataframes"

    class_labels = [
        "no_instrument",
        "instrument_detected",
        "gripping"
    ]

    cholec_df = pd.DataFrame(columns=[
        "image_path", "class", "time", "video_idx", "tool_forceps"
    ])
    videos = os.listdir(img_base_path)
    amount_videos = len(videos)
    for z in range(amount_videos):
        vid_df = pd.DataFrame()
        img_path_for_vid = img_base_path / videos[z]
        img_list = sorted(img_path_for_vid.glob('*.png'))
        img_list = [str(i.relative_to(img_base_path)) for i in img_list]
        vid_df["image_path"] = img_list
        vid_df["video_idx"] = [z] * len(img_list)
        # add image class
        videopath = videos[z] + "-timestamp.txt"
        vid_time_and_phase = annot_timephase_path / videopath
        phases = pd.read_csv(vid_time_and_phase, sep=' ', header=0, names=['Frame', 'Phase'])
        for j, p in enumerate(class_labels):
            phases["Phase"] = phases["Phase"].replace({p: j})

        tools_df = []
        for k in range(len(phases)):
            if phases['Phase'].iloc[k] == class_labels.index('no_instrument'):
                tools_df.append([k, 0])
            else:
                tools_df.append([k, 1])
        tools_df = np.array(tools_df)
        short_length = len(tools_df)

        tools_df = pd.DataFrame(tools_df[:, 1:],
                                columns=[
                                    "tool_forceps"
                                ])

        vid_df = pd.concat([vid_df[:short_length], phases], axis=1)
        vid_df = pd.concat([vid_df[:short_length], tools_df], axis=1)
        print(
            f"len(img_list): {len(img_list)} - vid_df.shape[0]:{vid_df.shape[0]} - len(tools_df):{len(tools_df)} - len(phases):{len(phases)}"
        )
        vid_df = vid_df.rename(columns={
            "Phase": "class",
            "Frame": "time",
        })
        cholec_df = cholec_df.append(vid_df, ignore_index=True, sort=False)

    print("DONE")
    print(cholec_df.shape)
    print(cholec_df.columns)
    print(cholec_df)
    cholec_df.to_pickle(out_path / "cholec_split_250px_25fps.pkl")


if __name__ == "__main__":
    pd.set_option('display.max_columns', None)
    root_dir = "/home/guests/shared/phase_detection"
    write_pkl(root_dir)


'''
    for i in tqdm(range(1, 81)):
        vid_df = pd.DataFrame()
        img_path_for_vid = img_base_path / f"video{i:02d}"
        img_list = sorted(img_path_for_vid.glob('*.png'))
        img_list = [str(i.relative_to(img_base_path)) for i in img_list]
        vid_df["image_path"] = img_list
        vid_df["video_idx"] = [i] * len(img_list)
        # add image class
        vid_time_and_phase = annot_timephase_path / f"video{i:02d}-timestamp.txt"
        phases = pd.read_csv(vid_time_and_phase, sep='\t')
        for j, p in enumerate(class_labels):
            phases["Phase"] = phases.Phase.replace({p: j})

        vid_tools = annot_tool_path / f"video{i:02d}-tool.txt"
        tools_short = pd.read_csv(vid_tools, sep='\t')
        tools_df = []
        for row in tools_short.itertuples(index=False):
            numbers_of_repetitions = 25
            tools_df.extend([list(row)] * numbers_of_repetitions)
        tools_df.append(tools_df[-1])
        tools_df = np.array(tools_df)

        tools_df = pd.DataFrame(tools_df[:, 1:],
                                columns=[
                                    "tool_forceps"
                                ])

        vid_df = pd.concat([vid_df, phases], axis=1)
        vid_df = pd.concat([vid_df, tools_df], axis=1)
        print(
            f"len(img_list): {len(img_list)} - vid_df.shape[0]:{vid_df.shape[0]} - len(tools_df):{len(tools_df)} - len(phases):{len(phases)}"
        )
        vid_df = vid_df.rename(columns={
            "Phase": "class",
            "Frame": "time",
        })
        cholec_df = cholec_df.append(vid_df, ignore_index=True, sort=False)
'''