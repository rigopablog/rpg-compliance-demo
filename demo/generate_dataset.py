"""Synthetic labeled transactions (PaySim/IEEE-CIS style fields). NOT real data.
Real sets: PaySim Kaggle 6M synthetic mobile money; IEEE-CIS 590k anonymized labeled.
Download manually with Kaggle terms; this generator keeps demo offline/light."""
import csv, random, os
random.seed(42)
def gen(n=1000,path="data/transactions_synthetic.csv"):
    os.makedirs(os.path.dirname(path),exist_ok=True)
    with open(path,"w",newline="") as f:
        w=csv.writer(f); w.writerow(["tx_id","amount","type","hour","velocity_24h","amount_vs_avg","is_fraud_label_synthetic"])
        for i in range(n):
            fraud=1 if random.random()<0.03 else 0
            amt=round(random.uniform(9000,9900) if fraud and random.random()<.5 else random.uniform(5,3000),2)
            w.writerow([f"SYN-{i}",amt,random.choice(["cash","wire","card","casino"]),random.randint(0,23),random.randint(5,20) if fraud else random.randint(0,4),round(random.uniform(3,9) if fraud else random.uniform(.2,2),2),fraud])
    print(path,n,"rows synthetic labeled")
if __name__=="__main__": gen()
