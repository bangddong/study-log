import React from "react"

import StaticPage from "components/StaticPage"
import { links } from "../../blog-config"

const PrivacyPage = () => (
  <StaticPage
    title="개인정보처리방침"
    description="dhbang tech blog의 개인정보처리방침입니다. 광고와 댓글에 쓰이는 쿠키를 안내합니다."
    path="/privacy/"
  >
    <p>
      dhbang tech blog(이하 "이 블로그")는 방문자의 개인정보를 직접 수집하거나
      저장하지 않습니다. 회원 가입이나 별도의 입력 양식이 없습니다. 다만 아래의
      외부 서비스가 쿠키 등을 통해 정보를 처리할 수 있어 그 내용을 안내합니다.
    </p>

    <h2>광고 (Google AdSense)</h2>
    <p>
      이 블로그는 Google AdSense 광고를 게재합니다. Google을 비롯한 제3자 광고
      사업자는 쿠키를 사용해 방문자가 이 블로그와 다른 웹사이트를 방문한 기록을
      바탕으로 광고를 게재할 수 있습니다.
    </p>
    <ul>
      <li>
        Google의 광고 쿠키 사용에 대한 설명:{" "}
        <a href="https://policies.google.com/technologies/ads?hl=ko">
          Google 광고 정책
        </a>
      </li>
      <li>
        맞춤 광고는{" "}
        <a href="https://adssettings.google.com/">Google 광고 설정</a>에서 끌
        수 있습니다.
      </li>
      <li>
        제3자 사업자의 맞춤 광고 쿠키는{" "}
        <a href="https://www.aboutads.info/choices/">www.aboutads.info</a>에서
        거부할 수 있습니다.
      </li>
    </ul>

    <h2>댓글 (giscus)</h2>
    <p>
      글 아래 댓글은 GitHub Discussions 기반의 giscus로 동작합니다. 댓글을
      남기려면 GitHub 계정으로 로그인해야 하며, 작성한 댓글과 계정 정보는
      GitHub의 개인정보처리방침에 따라 처리됩니다. 이 블로그는 그 정보를 따로
      보관하지 않습니다.
    </p>

    <h2>호스팅과 글꼴</h2>
    <p>
      이 블로그는 GitHub Pages에서 제공되고 Google Fonts의 글꼴을 불러옵니다.
      이 과정에서 각 서비스가 접속 IP 등 기술적인 접속 기록을 남길 수 있으며,
      이는 각 서비스의 정책을 따릅니다.
    </p>

    <h2>쿠키 거부</h2>
    <p>
      브라우저 설정에서 쿠키 저장을 거부할 수 있습니다. 쿠키를 거부해도 글을
      읽는 데에는 지장이 없지만, 댓글 작성 등 일부 기능이 제한될 수 있습니다.
    </p>

    <h2>문의</h2>
    <p>
      개인정보와 관련한 문의는{" "}
      <a href={links.email}>{links.email.replace("mailto:", "")}</a>로 보내
      주세요.
    </p>

    <p>시행일: 2026년 12월 14일</p>
  </StaticPage>
)

export default PrivacyPage
