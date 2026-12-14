// ulasan/utils/RingkasanTabel0449.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanTabel0449(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.dialog.title"));
  lines.push(t("ulasan.form.action"));
  lines.push(t('ulasan.banner.notice'));
  lines.push(t('ulasan.footer.hint'));
  lines.push(t ("ulasan.dialog.cta"));
  lines.push("pakai t('ulasan.summary.hint') untuk teks");
  return lines;
}

