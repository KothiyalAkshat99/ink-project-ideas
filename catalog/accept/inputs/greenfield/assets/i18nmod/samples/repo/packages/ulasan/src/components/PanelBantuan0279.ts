// ulasan/components/PanelBantuan0279.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelBantuan0279(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.header.subtitle'));
  lines.push(t("ulasan.detail.cta"));
  lines.push("pakai t('ulasan.summary.help') untuk teks");
  lines.push(tp('ulasan.count.reviews', items.length));
  lines.push(t('ulasan.form.notice'));
  lines.push(tracker.t('klik'));
  return lines;
}

