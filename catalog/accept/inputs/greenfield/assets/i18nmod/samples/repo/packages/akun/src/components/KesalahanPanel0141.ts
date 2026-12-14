// akun/components/KesalahanPanel0141.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanPanel0141(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('akun.footer.notice'));
  lines.push("pakai t('akun.empty.action') untuk teks");
  lines.push(
    tp(
      'akun.count.photos',
      items.length,
    ),
  );
  lines.push(t('akun.summary.hint', { amount: fmtRp(total) }));
  lines.push(t("akun.footer.notice"));
  return lines;
}

