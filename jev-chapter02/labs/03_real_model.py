"""Original chapter's illustrative interface; not runtime-verified.
Requires a compatible Transformers release, checkpoint and sufficient GPU/RAM.
Run only after checking model card; opt in explicitly to download weights.
"""
import argparse

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', action='store_true', help='Explicitly allow model download and inference')
    args = parser.parse_args()
    if not args.run:
        print('Illustrative only. Verify model card and hardware, then use --run.')
        return
    from transformers import pipeline
    decide = pipeline("decision", model="autotrust/GEV-26B-Decide")
    result = decide({
        "state": "课程价格有点贵，我再考虑一下，下周联系我吧。",
        "questions": {
            "followup_requested": {
                "type": "noul",
                "instructions": "客户是否希望后续联系？"
            },
            "next_action": {
                "type": "choice",
                "criteria": {
                    "explain": "继续介绍课程",
                    "followup": "创建后续跟进任务",
                    "human": "转接人工销售",
                    "stop": "停止联系"
                }
            }
        }
    })
    print(result)

if __name__ == '__main__':
    main()
