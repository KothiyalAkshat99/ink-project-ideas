// ulasan/components/RingkasanMenu0204.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanMenu0204(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.banner.note"));
  lines.push(t('ulasan.footer.caption'));
  lines.push(t ('ulasan.summary.action'));
  lines.push("pakai t('ulasan.empty.subtitle') untuk teks");
  lines.push(t("ulasan.list.caption"));
  lines.push(t("ulasan.dialog.notice"));
  return lines;
}

