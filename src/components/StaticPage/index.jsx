import React from "react"
import styled from "styled-components"

import Layout from "components/Layout"
import SEO from "components/SEO"
import { siteUrl } from "../../../blog-config"

// 소개·개인정보처리방침처럼 글이 아닌 고정 페이지의 공통 틀.
const Wrapper = styled.article`
  max-width: 680px;
  margin: 40px auto 0;
  padding: 0 15px;
  line-height: 1.8;
  color: ${props => props.theme.colors.text};

  & h1 {
    font-size: 28px;
    margin-bottom: 24px;
  }
  & h2 {
    font-size: 20px;
    margin: 32px 0 12px;
  }
  & p,
  & li {
    margin-bottom: 10px;
  }
  & ul {
    padding-left: 20px;
  }
  & a {
    color: ${props => props.theme.colors.text};
    text-decoration: underline;
  }
`

const StaticPage = ({ title, description, path, children }) => (
  <Layout>
    <SEO title={title} description={description} url={`${siteUrl}${path}`} />
    <Wrapper>
      <h1>{title}</h1>
      {children}
    </Wrapper>
  </Layout>
)

export default StaticPage
