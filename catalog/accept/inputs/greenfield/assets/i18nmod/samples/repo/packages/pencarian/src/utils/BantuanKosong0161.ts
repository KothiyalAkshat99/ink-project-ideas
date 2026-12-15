// pencarian/utils/BantuanKosong0161.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanKosong0161(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.dialog.action', { amount: fmtRp(total) }));
  lines.push("pakai t('pencarian.footer.label') untuk teks");
  lines.push(
    tp(
      'pencarian.count.reviews',
      items.length,
    ),
  );
  lines.push(t('pencarian.summary.label'));
  lines.push(t('pencarian.dialog.notice'));
  lines.push("pakai t('pencarian.summary.title') untuk teks");
  return lines;
}

