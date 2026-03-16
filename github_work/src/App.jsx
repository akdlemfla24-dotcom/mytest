import React from "react";
import img01 from "../image/img01.png";
import img02 from "../image/img02.jpg";
import img03 from "../image/img03.jpg";
import img04 from "../image/img04.png";
import img05 from "../image/img05.jpg";
import img06 from "../image/img06.jpg";
import img07 from "../image/img07.jpg";
import img08 from "../image/img08.jpg";
import img09 from "../image/img09.jpg";
import img10 from "../image/img10.jpg";
import man from "../image/man.png";
import woman from "../image/woman.png";

const feeds = [
  { id: 1, userName: "gold_trader", avatar: man, image: img01, likes: 128, comment: "오늘 금값 실화야?" },
  { id: 2, userName: "daily_life", avatar: woman, image: img02, likes: 342, comment: "주말 브런치 ☕" },
  { id: 3, userName: "city_view", avatar: man, image: img03, likes: 221, comment: "야경 미쳤다 ✨" },
  { id: 4, userName: "coffee_holic", avatar: woman, image: img04, likes: 89, comment: "하루 한 잔은 필수" },
  { id: 5, userName: "hiking", avatar: man, image: img05, likes: 176, comment: "등산 후 한 컷 🏔" },
  { id: 6, userName: "foodie", avatar: woman, image: img06, likes: 412, comment: "이 집 진짜 맛집" },
  { id: 7, userName: "minimal", avatar: woman, image: img07, likes: 205, comment: "미니멀 인테리어 도전" },
  { id: 8, userName: "travel_log", avatar: man, image: img08, likes: 301, comment: "다음 여행지는 어딜까" },
  { id: 9, userName: "catlover", avatar: woman, image: img09, likes: 520, comment: "냥이랑 함께 💕" },
  { id: 10, userName: "sunset", avatar: man, image: img10, likes: 267, comment: "노을이 참 예쁜 날" },
];

export function App() {
  return (
    <div className="app">
      <header className="top-nav">
        <div className="logo">InstaClone</div>
        <div className="nav-actions">
          <span className="dot" />
          <span className="dot" />
          <span className="dot" />
        </div>
      </header>

      <main className="feed-container">
        {feeds.map((feed) => (
          <article key={feed.id} className="feed-card">
            <header className="feed-header">
              <div className="feed-user">
                <img src={feed.avatar} alt={feed.userName} className="avatar" />
                <div className="user-text">
                  <span className="user-name">{feed.userName}</span>
                  <span className="user-sub">오늘 · 3.75g</span>
                </div>
              </div>
              <button className="more-btn" aria-label="더보기">
                ···
              </button>
            </header>

            <div className="feed-image-wrapper">
              <img src={feed.image} alt={feed.comment} className="feed-image" />
            </div>

            <section className="feed-actions">
              <div className="left-actions">
                <button className="icon-btn" aria-label="좋아요">
                  ♥
                </button>
                <button className="icon-btn" aria-label="댓글">
                  💬
                </button>
                <button className="icon-btn" aria-label="공유">
                  ✈
                </button>
              </div>
              <button className="icon-btn save" aria-label="저장">
                ⧉
              </button>
            </section>

            <section className="feed-meta">
              <div className="likes">좋아요 {feed.likes.toLocaleString()}개</div>
              <div className="caption">
                <span className="user-name">{feed.userName}</span>
                <span className="caption-text"> {feed.comment}</span>
              </div>
              <button className="view-comments">댓글 더 보기</button>
            </section>
          </article>
        ))}
      </main>
    </div>
  );
}

