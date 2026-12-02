---
title: '클러스터보다 오래 살게 만든 것은 따로 지워야 한다. EKS 실습기 ⑭, 전부 지우고 비용을 결산하는 법'
date: '2026-12-01'
tags:
  - AWS
  - EKS
series: AWS EKS 실습기
emoji: ''
---
> **AWS 프리티어 \$200으로 EKS 실습하기 ⑭** · 💰 지우는 편이라 **\$0**, 청구서를 조회할 때마다 1센트

⑬편까지 쓰고 나서 이 편의 결산 숫자를 뽑으려고 Cost Explorer를 하루 단위로 열어 봤습니다. 11월 7일부터 16일까지는 매일 \$0.00이었고 17일에는 \$0.11이 찍혔습니다. 그런데 18일부터는 거의 매일 2센트쯤이 이어지고 있었습니다. 17일은 ⑧~⑩편의 명령을 다시 돌려 본 날이고, 그날 마지막에 `tofu destroy`로 클러스터를 부순 것까지 확인했습니다. 그렇다면 그 뒤로 2주 동안 돈을 받은 것은 무엇이었을까요?


범인은 클러스터가 아니라 클러스터보다 오래 살게 만든 것들이었습니다. ⑥편의 ECR, ⑧편의 시크릿, ⑩편의 디스크, 그리고 ④편의 VPC입니다. 이 넷은 클러스터를 부숴도 남도록 일부러 다른 층에 두었습니다. 그래서 실습 때마다 치던 `tofu destroy`로는 지워지지 않습니다. 이 편에서는 그 층들을 마지막으로 지우는 순서를 정리하고, 시리즈 전체에 든 돈을 본편과 번외로 나눠 결산합니다.

> eks-lab에서 클러스터를 지우는 명령은 매번 쳤지만, 오래 살게 만든 것을 지우는 명령은 한 번도 치지 않았습니다.

---


## 남은 것은 일부러 오래 살게 만든 층이었습니다


AWS에 직접 물어보니 남아 있던 것은 네 가지였습니다. 이름이 전부 `eks-lab`으로 시작해서 아래 명령 네 줄로 찾을 수 있었습니다. 이미지와 서브넷 개수는 조회를 몇 줄 더 해서 셌습니다.


```bash
aws secretsmanager list-secrets --query 'SecretList[].Name'
aws ec2 describe-volumes --query 'Volumes[].[VolumeId,Size,State]'
aws ecr describe-repositories --query 'repositories[].repositoryName'
aws ec2 describe-vpcs --filters Name=is-default,Values=false \
  --query 'Vpcs[].Tags[?Key==`Name`].Value'
```


```plain text
시크릿   eks-lab/app
디스크   vol-0a9dbfc303ec235e2   1GiB   available (어디에도 붙어 있지 않음)
ECR      eks-lab/app             이미지 1장
VPC      eks-lab-vpc             서브넷 2, 인터넷 게이트웨이 1, 라우팅 테이블 2(기본 1 포함)
```


여러 조회의 출력을 한데 모아 읽기 좋게 줄였고, 값은 그날 나온 그대로입니다.


이 넷이 남은 것은 사고가 아니라 설계였습니다. ④편에서는 무료인 네트워크를 굳이 부수지 않는다고 했습니다. ⑥편에서는 이미지를 매번 다시 굽지 않으려고 ECR을 `0-bootstrap`으로 옮겼습니다. ⑧편의 시크릿과 ⑩편의 디스크도 같은 층에 두었습니다. 디스크에는 `prevent_destroy`까지 걸었습니다. 실습하는 동안에는 이 설계 덕분에 클러스터만 부수면 됐는데, 실습이 끝나면 바로 그 설계가 정리를 막습니다.


세 층이 살아 있는 기간을 나란히 놓으면 이렇습니다. 막대가 길수록 `tofu destroy`를 칠 일이 드물었고, 그래서 이번에 남은 것도 위의 두 줄에서 나왔습니다.


```plain text
0-bootstrap  ████████████████████████████████████  ECR, 시크릿, 디스크, state 버킷
1-network        ███████████████████████████████  VPC, 서브넷
2-cluster            ██   ██   ██   ██   ██   ██   실습하는 한두 시간만
편           3   4   5                 11      14
```


돈을 받은 것은 넷 중 셋입니다. 11월 18일부터 2주 동안 시크릿이 \$0.17쯤으로 가장 컸고 디스크가 4센트였습니다. ECR에 남은 이미지 한 장(116MiB)은 1센트에 못 미쳤고 VPC는 ④편에서 본 대로 \$0이었습니다. 금액은 작지만 ①편에서 말씀드린 하룻밤 사고와 같은 종류의 일이 규모만 줄어 다시 일어난 셈입니다. 지웠다고 믿은 것과 실제로 지워진 것이 달랐습니다.


사정이 하나 더 있었습니다. 11월 17일에 저는 확인용으로 state를 노트북의 임시 폴더에 두었는데, 2주 사이에 그 폴더가 정리되며 state도 사라졌습니다. state가 없으면 OpenTofu는 무엇을 만들었는지 몰라 `tofu destroy`를 칠 수 없으니 AWS CLI로 하나씩 지웠습니다. 아래는 그날의 명령에 이름으로 ID를 찾는 줄을 붙인 것이고, 붙인 조회 줄은 실행해 보지 않았습니다.


```bash
aws secretsmanager delete-secret --secret-id eks-lab/app --force-delete-without-recovery
VOL=$(aws ec2 describe-volumes --filters Name=tag:Name,Values=eks-lab-db \
  --query 'Volumes[0].VolumeId' --output text)
aws ec2 delete-volume --volume-id $VOL
aws ecr delete-repository --repository-name eks-lab/app --force

V=$(aws ec2 describe-vpcs --filters Name=tag:Name,Values=eks-lab-vpc \
  --query 'Vpcs[0].VpcId' --output text)
IGW=$(aws ec2 describe-internet-gateways --filters Name=attachment.vpc-id,Values=$V \
  --query 'InternetGateways[0].InternetGatewayId' --output text)
RT=$(aws ec2 describe-route-tables --filters Name=vpc-id,Values=$V Name=tag:Name,Values=eks-lab-public-rt \
  --query 'RouteTables[0].RouteTableId' --output text)
aws ec2 detach-internet-gateway --internet-gateway-id $IGW --vpc-id $V
aws ec2 delete-internet-gateway --internet-gateway-id $IGW
for SUB in $(aws ec2 describe-subnets --filters Name=vpc-id,Values=$V \
  --query 'Subnets[].SubnetId' --output text); do
  aws ec2 delete-subnet --subnet-id $SUB
done
aws ec2 delete-route-table --route-table-id $RT
aws ec2 delete-vpc --vpc-id $V
```


12월 1일 22시 3분 23초에 시작해 35초에 끝났으니 12초 걸렸습니다. 다만 손으로 지울 때는 순서를 사람이 정해야 합니다. 인터넷 게이트웨이는 VPC에서 떼어 낸 뒤에야 지워지고, 라우팅 테이블은 서브넷이 사라져 연결이 풀린 뒤에야, VPC는 그 모두가 사라진 뒤에야 지워집니다. state가 있었다면 OpenTofu가 참조를 따라 이 순서를 정했을 테니, state는 마지막에 깨끗이 지우기 위해서도 잘 간수해야 합니다.


---


## 지우는 순서는 만든 순서의 반대입니다


이제 따라 하신 분이 state를 그대로 가지고 있다는 전제로 전부 지우는 순서를 정리합니다. 원칙은 ⑤편에서 본 것처럼 만든 순서의 반대입니다. 아래 그림에서는 넷째 칸이 왜 유난히 손이 많이 가는지를 눈여겨보시기 바랍니다.


![Anim.12 — 쿠버네티스, 2-cluster, 1-network, 0-bootstrap 순서로 부수고 청구서로 확인합니다. 그림은 AI가 코드로 그렸습니다](https://dhbang.co.kr/images/aws-eks/anim12-teardown-order.svg)


첫째와 둘째 칸은 실습 때마다 하던 그대로입니다. ⑪편까지 따라 하셨다면 Ingress를 먼저 지우고 로드밸런서가 0개인 것을 봅니다. 이어서 ⑩편의 순서대로 앱과 데이터베이스, PVC와 PV를 지운 뒤에 클러스터를 부숩니다. 그다음 ⑤편의 확인 명령으로 클러스터와 인스턴스, 로드밸런서가 모두 비었는지 봅니다.


```bash
kubectl delete ingress app --timeout=180s
aws elbv2 describe-load-balancers --query 'length(LoadBalancers)' --output text
```


로드밸런서 수가 0으로 나오면 클러스터를 부숩니다. ⑪편까지 하셨다면 `22 destroyed`, ⑩편까지만 하셨다면 `19 destroyed`가 나옵니다.


```bash
cd 2-cluster && tofu destroy && cd ..
```


셋째 칸의 네트워크는 시리즈 내내 남겨 두었던 층입니다. VPC와 서브넷, 라우팅 테이블은 원래 요금이 없어서 남겨 둬도 청구서에는 0으로 찍힙니다. 그래도 지우는 것은 다음에 이 계정을 쓸 때를 위해서입니다. 정체를 모르는 VPC가 남아 있으면 그것을 지워도 되는지부터 다시 따져야 합니다.


```bash
cd 1-network && tofu destroy && cd ..
```


클러스터가 남아 있으면 노드와 그 네트워크 장치가 아직 서브넷을 쓰고 있어서 이 명령은 서브넷을 지우지 못합니다. 둘째 칸의 확인을 건너뛰지 말아야 하는 이유가 여기에도 있습니다.


---


## 마지막 층은 일부러 지우기 어렵게 만든 층입니다


넷째 칸의 `0-bootstrap`은 왜 한 번의 `tofu destroy`로 끝나지 않을까요? 이 층에는 지우지 말라고 걸어 둔 장치가 셋 있습니다. ⑩편의 디스크에 건 `prevent_destroy`, 이미지가 남은 ECR 저장소, 그리고 자기 state를 담은 S3 버킷입니다. 셋 다 실습하는 동안 실수를 막으려고 둔 것이라, 정리할 때는 하나씩 직접 풀어야 합니다.


디스크부터 보면 `prevent_destroy`는 ⑩편에서 말씀드린 대로 계획 단계에서 destroy를 멈춥니다. 그대로 치면 `Error: Resource instance cannot be destroyed`가 디스크를 가리키고, 아무것도 지워지지 않습니다.


풀려면 `db-volume.tf`에서 `lifecycle` 블록을 지우면 됩니다. 그 전에 디스크 안의 데이터가 정말 필요 없는지 확인합니다. 이 시리즈의 디스크에는 ⑩편에서 심은 확인용 값만 들어 있으니 그대로 지워도 됩니다.


ECR은 이미지가 남아 있으면 저장소가 지워지지 않습니다. 제 원본 서비스를 닫은 11월 6일에는 저장소 세 개를 `--force`로 이미지째 지웠습니다. 그리고 `tofu state rm`으로 state에서 뺐습니다. 이미 지운 것을 state에서 빼는 것이라 `prevent_destroy`를 우회하는 것과는 다릅니다. 그날 지운 이미지는 4.41GB였고 저장소 하나에 명령 하나씩이면 끝났습니다.


```bash
aws ecr delete-repository --repository-name eks-lab/app --force
cd 0-bootstrap && tofu state rm aws_ecr_lifecycle_policy.app aws_ecr_repository.app && cd ..
```


가장 까다로운 것은 S3 버킷입니다. ③편에서 이 층은 자기가 만든 버킷으로 state를 옮겼습니다. 그 버킷을 지우면 OpenTofu는 지우는 도중에 state를 쓸 곳을 잃습니다. 그래서 먼저 ③편의 이사를 거꾸로 해서 state를 노트북으로 되돌립니다. `backend.tf`를 지우고 `tofu init -migrate-state`를 하면 state를 로컬로 옮기겠냐고 묻습니다.


```bash
cd 0-bootstrap
rm backend.tf
tofu init -migrate-state
ls -l terraform.tfstate
```


`yes`를 입력하고, 마지막 줄에서 `terraform.tfstate`가 0바이트가 아닌 크기로 다시 보이면 이사가 끝난 것입니다.


버킷에는 버전 관리를 켜 두었으니 state가 고쳐질 때마다 옛 버전이 쌓여 있습니다. 버전이 하나라도 남은 버킷은 지워지지 않아서, 원본에서 백업 버킷을 지울 때도 버전 249개를 먼저 지워야 했습니다.


아래 두 `aws` 줄은 남은 버전과 삭제 표시를 목록으로 뽑아 한 번에 지웁니다. 찍힌 숫자가 `versions.json`에 담긴 항목 수와 같으면 버킷이 빈 것입니다. 그 뒤 `tofu destroy`를 치면 버킷과 잠금 테이블, 예산, 시크릿, 디스크, 인증서 등 나머지가 함께 지워집니다.


```bash
B="<본인만의-버킷-이름>"
aws s3api list-object-versions --bucket "$B" --query '{Objects: [Versions[].{Key:Key,VersionId:VersionId}, DeleteMarkers[].{Key:Key,VersionId:VersionId}][]}' --output json > versions.json
aws s3api delete-objects --bucket "$B" --delete file://versions.json --query 'length(Deleted)'
tofu destroy
cd ..
```


다만 `delete-objects`는 한 번에 1,000개까지만 받고, 목록이 그보다 길면 요청 전체를 거절해 아무것도 지우지 않습니다. 실습 동안 state를 1,000번 넘게 고치지 않았다면 걱정할 일은 아닙니다. 혹시 `MalformedXML` 에러가 나면 `tofu destroy` 전에 콘솔의 버킷 화면에서 「비우기」를 씁니다. 버전까지 지워진다고 안내되어 있으나 제가 확인한 것은 위의 CLI 쪽입니다.


제 원본은 계정을 계속 쓰려고 이 버킷을 남겼기 때문에, 이 넷째 칸은 12월 2일에 같은 구성을 따로 만들어 이 순서 그대로 밟아 봤습니다. 글에 실린 코드로 state 버킷과 잠금 테이블, ECR, 시크릿, 디스크를 만들었습니다. 그리고 state를 버킷으로 옮기고 이미지를 하나 올려 둔 상태에서 시작했습니다.


첫 `tofu destroy`는 위의 에러로 디스크에서 멈췄고, 그 뒤로는 막힘 없이 `Destroy complete! Resources: 9 destroyed.`까지 갔습니다. 로컬로 돌아온 state는 12,603바이트였고 버킷에는 버전이 세 개 남아 있었습니다.


다만 예산 알림과 이상 탐지, GitHub OIDC, 인증서는 이 검증에서 뺐습니다. 이상 탐지와 OIDC는 제 계정에 원본의 것이 이미 하나씩 있어 겹치고, 예산은 알림 메일이, 인증서는 DNS 검증이 따라오기 때문입니다. 그래서 여러분 화면의 destroy 숫자는 9보다 큽니다. 이 넷에는 지우는 것을 막는 장치가 없으니 순서는 달라지지 않습니다.


계정을 계속 쓰실 생각이라면 넷째 칸을 전부 지울 필요는 없습니다. 제 원본은 11월 6일에 서비스 전용 리소스를 모두 지웠습니다. 남긴 것은 state 버킷과 잠금 테이블, 예산 알림, 이상 탐지, GitHub OIDC 역할 다섯 가지입니다. 그 뒤 열흘 동안 하루 사용액이 매일 \$0.00이었으니, 이 다섯 가지는 남겨 둬도 돈이 나가지 않는 것을 청구서로 확인한 셈입니다. 예산 알림은 오히려 남겨 둘수록 좋습니다.


---


## 다섯 구간을 더하면 \$17.38이고 낸 돈은 \$0입니다


그러면 이 시리즈에는 모두 얼마가 들었을까요? 첫 요금이 찍힌 7월 15일부터 12월 1일까지를 다섯 구간으로 나눴습니다. 요금이 0이던 11월 7~16일은 뺐습니다. 아래 금액은 크레딧을 빼기 전의 사용액이고, 같은 기간 크레딧이 같은 금액만큼 빠져서 실제로 청구된 돈은 \$0입니다.


```bash
aws ce get-cost-and-usage --time-period Start=2026-07-01,End=2026-12-02 \
  --granularity MONTHLY --metrics UnblendedCost \
  --group-by Type=DIMENSION,Key=RECORD_TYPE
```


`RECORD_TYPE`으로 나누면 `Usage`(쓴 만큼)와 `Credit`(크레딧이 덮은 만큼)이 따로 나옵니다. 그냥 조회하면 둘이 상쇄된 0에 가까운 값만 보입니다. 그래서 크레딧으로 실습할 때는 이렇게 나눠 봐야 얼마를 썼는지 알 수 있습니다. 제 계정은 다섯 달 동안 `Usage`가 \$17.38, `Credit`이 -\$17.38이었습니다. 구간별 금액은 `Usage`만 걸러 `--granularity DAILY`로 받은 하루 값을 날짜로 더한 것입니다.


![Anim.13 — 다섯 구간을 더하면 \$17.38입니다. 2026년 12월 1일 Cost Explorer 조회값이고 그림은 AI가 코드로 그렸습니다](https://dhbang.co.kr/images/aws-eks/anim13-final-bill.svg)


첫 칸의 본편 원본은 ①편에서 \$5.87이라고 말씀드린 구간입니다. 같은 기간을 12월 1일에 다시 조회하니 \$5.95로 8센트가 늘어 있었습니다. ①편의 숫자는 10월 6일까지 잡힌 값이라 그 뒤에 늦게 들어온 요금이 더해진 것으로 보입니다. 이 칸에는 하룻밤 사고의 \$2 가까운 몫과 두 달 넘게 세워 둔 볼륨의 보관료가 들어 있습니다.


둘째 칸의 ⑫편은 머리말에 정가로 \$1.9쯤이라고 적었습니다. 같은 열흘을 청구서로 보면 보관료까지 더해 \$1.65였는데, ⑤편에서 말씀드린 대로 정가로 계산한 것과 청구된 것이 늘 같지는 않습니다. 이 열흘에는 ⑪편 본편을 처음부터 다시 따라 해 본 10월 16일의 재현도 섞여 있으니 순수한 번외 값은 이보다 조금 적습니다.


가장 큰 칸은 실습이 아니라 셋째 칸입니다. ⑬편에서 실제 서비스를 평일 창에 올려 보려던 3주에 \$9.45가 들었습니다. 여기에는 창을 열 때 켠 클러스터 말고도 운영 데이터베이스를 올린 EC2 서버가 들어 있습니다. 그 서버 하나가 한 달에 \$12.9쯤이었으니 이 칸의 상당 부분은 서버를 켜 둔 값입니다.


넷째와 다섯째 칸이 이 편의 이야기입니다. ⑧~⑩편을 다시 돌린 하루는 11센트였는데, 그 뒤에 지우지 않고 둔 2주가 그 두 배인 22센트가 됐습니다. 금액이 작아서 웃고 넘길 수도 있지만 ①편의 빨간 칸이 그랬듯 일한 시간보다 잊은 시간이 더 비쌌다는 구조는 같습니다.


①편에서는 사고 없이 본편만 한 달 안에 따라 하면 클러스터 요금이 \$2 미만이고 보관료를 더해도 \$3 안쪽이라고 어림했습니다. 이 어림은 지금도 유효하다고 봅니다. 제 \$17.38 가운데 본편에 꼭 필요했던 몫은 첫 칸에서 사고와 긴 보관료를 뺀 나머지와 넷째 칸뿐입니다. 나머지는 번외와 실수가 만든 숫자입니다. 남은 크레딧은 \$200에서 \$17.38을 뺀 \$182쯤이고 만료일은 2027년 1월 15일입니다.


---


## 청구서로 하는 확인은 이틀 늦고 매번 1센트입니다


이번에 남은 것을 찾은 것은 청구서였지만, 청구서가 언제나 좋은 확인 수단인 것은 아닙니다. Cost Explorer의 값은 하루쯤 늦게 들어오고 며칠 동안 조금씩 바뀝니다. ①편의 \$5.87이 지금 \$5.95가 된 것도 그래서입니다. 12월 1일에 지운 것이 정말 0이 됐는지는 2일과 3일의 하루 사용액을 봐야 압니다. 그래서 지운 날 할 수 있는 확인은 아래처럼 AWS에 직접 묻는 것뿐입니다.


```bash
aws eks list-clusters --query 'length(clusters)'
aws ec2 describe-volumes --query 'length(Volumes)'
aws elbv2 describe-load-balancers --query 'length(LoadBalancers)'
aws ec2 describe-addresses --query 'length(Addresses)'
aws ecr describe-repositories --query 'length(repositories)'
aws secretsmanager list-secrets --query 'length(SecretList)'
aws ec2 describe-vpcs --filters Name=is-default,Values=false --query 'length(Vpcs)'
```


제 계정에서는 이 일곱 줄과 함께 인스턴스, NAT 게이트웨이, 스냅숏까지 열 가지를 물었고 전부 0이 나왔습니다. 다만 이 목록도 이 시리즈가 만든 종류만 묻는 것이라, 다른 실습을 같은 계정에서 했다면 그 종류를 직접 더해야 합니다.


조회 비용도 있습니다. ①편에서 말씀드린 대로 Cost Explorer는 API로 한 번 물을 때마다 1센트를 받습니다. 이 편의 숫자를 뽑으며 여덟 번을 물었으니 12월 청구서에는 8센트가 찍힐 것입니다. 하루 단위로 나누고 서비스별로 나누고 사용 유형별로 나눌 때마다 한 번씩이라 생각보다 빨리 쌓입니다. 콘솔의 Cost Explorer 화면은 따로 요금을 받지 않으니 자주 볼 때는 화면으로 보시는 편이 낫습니다.


구간을 나눈 방식에도 한계가 있습니다. 같은 계정에서 실습과 운영 서비스를 함께 했기 때문에 날짜로 구간을 나눴을 뿐 리소스마다 꼬리표를 달아 나눈 것이 아닙니다. 셋째 칸에 서버 값이 섞여 있는 것이 그 결과입니다. 처음부터 실습용 리소스에 `Project=eks-lab` 같은 태그를 달아 두었다면 날짜가 아니라 태그로 나눌 수 있었습니다.


---


## AWS 바깥에도 지울 것이 세 군데 있습니다


AWS를 다 비우고 결산까지 했다고 정리가 끝난 것은 아닙니다. 이 시리즈는 몇 군데에 AWS 밖의 흔적을 남겼고, 그중 하나는 열쇠라서 남겨 두면 위험합니다. 이 절을 맨 끝에 둔 것도 그 열쇠 때문인데, 앞 절의 확인과 결산 명령이 모두 이 열쇠로 돌기 때문입니다.


②편에서 만든 액세스 키가 그 열쇠입니다. 그때 실습이 끝나면 삭제한다고 약속했습니다. 이 키는 지우기 전까지 계속 유효해서 노트북을 잃어버리면 그대로 계정의 열쇠가 됩니다. IAM 콘솔의 사용자 화면에서 키를 비활성화한 뒤 삭제하고 `~/.aws/credentials`의 해당 줄도 지웁니다. 저는 남은 크레딧을 다음 프로젝트에 쓰려고 계정을 남겼고 CLI도 계속 쓰고 있습니다. 그렇게 하신다면 키를 주기적으로 새로 만들어 바꾸시기 바랍니다.


⑥편에서 만든 GitHub의 `eks-lab` 레포는 지우거나 보관(archive)합니다. 레포를 지우면 OIDC로 들어오던 길도 쓸모가 없어지는데, AWS 쪽의 역할이 넷째 칸에서 지워졌는지도 확인합니다. ⑪편에서 인증서를 검증하려고 DNS에 넣은 CNAME 레코드도 이제 필요 없으니 DNS 관리 화면에서 지웁니다. 남겨 둬도 요금은 없지만 정체 모를 레코드가 되기 쉽습니다.


---


## 정리


| 할 일       | 명령이나 위치                                                            | 확인                                 |
| --------- | ------------------------------------------------------------------ | ---------------------------------- |
| 쿠버네티스 비우기 | Ingress, 앱, DB, PVC와 PV 순으로 삭제                                     | 로드밸런서 0                            |
| 클러스터 층    | `2-cluster`에서 `tofu destroy`                                       | `22 destroyed`(⑩편까지면 19), ⑤편 확인 명령 |
| 네트워크 층    | `1-network`에서 `tofu destroy`                                       | 기본이 아닌 VPC 0                       |
| 바탕 층      | `prevent_destroy` 풀기, ECR 강제 삭제, state 로컬로, 버킷 비우기, `tofu destroy` | 버킷, 시크릿, 디스크, ECR 0                |
| 결산        | Cost Explorer를 `RECORD_TYPE`으로                                     | `Usage`와 `Credit`이 따로              |
| 이틀 뒤      | 콘솔의 Cost Explorer 화면에서 하루 사용액                                      | \$0.00                              |
| 맨 마지막     | GitHub 레포, DNS CNAME, 액세스 키                                        | IAM 화면에 키 없음                       |


오래 살게 만든 층은 실습하는 동안 저를 지켜 주었지만 그만큼 지울 때는 손이 더 갑니다. 그래서 이 시리즈의 마지막 확인은 `Destroy complete!`가 아니라 이틀 뒤 청구서의 \$0.00입니다.


\$200으로 쿠버네티스를 배울 수 있느냐는 ①편의 물음에 이 시리즈는 한 달 안에 열 시간 남짓, \$3 안쪽이라고 답합니다. 다만 그 금액은 켠 것을 그날 지운다는 습관 위에서만 지켜집니다. 그동안 따라와 주셔서 감사합니다.


---


## 참고

- [AWS Cost Explorer 사용 설명서, Cost Explorer API 요금](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-api.html)
- [AWS CLI, ce get-cost-and-usage](https://docs.aws.amazon.com/cli/latest/reference/ce/get-cost-and-usage.html)
- [OpenTofu 문서, lifecycle의 prevent_destroy](https://opentofu.org/docs/language/meta-arguments/lifecycle/)
- [OpenTofu 문서, Backend 설정과 state 이전](https://opentofu.org/docs/language/settings/backends/configuration/)
- 제 원본 작업 일지와 전체 코드는 [switch-job-quest](https://github.com/bangddong/switch-job-quest) 레포에 있습니다.
> 이 글의 그림은 AI가 코드로 그렸습니다. 수치는 실제 청구·실행 기록이지만 배치나 표기에 오류가 있을 수 있으니, 그림보다 본문을 기준으로 읽어 주시기 바랍니다.
>
> 남은 리소스의 조회와 삭제, Cost Explorer 조회는 2026년 12월 1일에 제 계정에서 실행한 기록입니다. 리소스 ID는 그날의 실제 값이고 지금은 지워져 없습니다. 11월 6일의 ECR 강제 삭제와 버킷 버전 선삭제는 원본 서비스의 일지(`docs/eks-migration-log.md`)에 근거합니다. 넷째 칸의 순서는 2026년 12월 2일에 같은 구성을 따로 만들어 실행한 기록이며, 예산 알림과 이상 탐지, OIDC, 인증서는 그 구성에서 뺐습니다. 구간별 금액은 하루 단위 사용액을 날짜로 더한 것이라 셋째 칸에는 실습이 아닌 운영 서버의 값이 섞여 있습니다.
>
>
