import React from "react"
import { Link } from "gatsby"

import StaticPage from "components/StaticPage"
import { links } from "../../blog-config"

const AboutPage = () => (
  <StaticPage
    title="소개"
    description="dhbang tech blog가 무엇을 다루고 어떻게 쓰는지 소개합니다."
    path="/about/"
  >
    <p>
      dhbang tech blog는 개발자 dhbang이 직접 해 본 것을 적는 기술
      블로그입니다. 남의 자료를 옮겨 적기보다 실제로 돌려 보고, 막힌 곳과 그때
      내린 판단을 함께 남기는 것을 목표로 합니다.
    </p>

    <h2>다루는 주제</h2>
    <ul>
      <li>
        <Link to="/series/AWS-EKS-실습기">AWS EKS 실습기</Link>: 프리티어
        크레딧 안에서 쿠버네티스 클러스터를 만들고, 앱을 올리고, 전부 지우고
        비용을 결산하기까지의 기록입니다.
      </li>
      <li>
        AI 에이전트와 Claude Code: 에이전틱 설계 패턴, 하네스 엔지니어링, 컨텍스트와
        캐시가 실제로 어떻게 동작하는지 뜯어본 글입니다.
      </li>
      <li>
        Spring과 트러블슈팅: SAML SSO 연동처럼 업무에서 부딪힌 문제와 그 원인을
        정리한 글입니다.
      </li>
    </ul>

    <h2>글을 쓰는 방식</h2>
    <p>
      글은 Notion에서 쓰고, GitHub Actions가 마크다운으로 바꿔 이 사이트에
      배포합니다. 초안을 다듬고 숫자를 검수하는 데 AI 도구를 함께 쓰며, AI가
      그린 그림에는 그렇다고 밝혀 둡니다. 실습기의 명령과 금액은 직접 실행하고
      청구서로 확인한 값입니다.
    </p>

    <h2>연락처</h2>
    <ul>
      <li>
        GitHub: <a href={links.github}>{links.github.replace("https://", "")}</a>
      </li>
      <li>
        이메일: <a href={links.email}>{links.email.replace("mailto:", "")}</a>
      </li>
    </ul>
    <p>
      글에 틀린 내용이 있으면 각 글 아래 댓글이나 이메일로 알려 주시면
      고치겠습니다.
    </p>
  </StaticPage>
)

export default AboutPage
