// ulasan/utils/BannerFormulir0467.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerFormulir0467(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.footer.cta'));
  lines.push(t('ulasan.error.action'));
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.summary.notice'));
  lines.push("pakai t('ulasan.form.notice') untuk teks");
  lines.push(t('ulasan.summary.notice'));
  lines.push(
    tp(
      'ulasan.count.items',
      items.length,
    ),
  );
  return lines;
}

