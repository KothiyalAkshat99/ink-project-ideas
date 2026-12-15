// shared/utils/RingkasanKesalahan0473.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKesalahan0473(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.empty.caption'));
  lines.push(t('shared.footer.title'));
  lines.push(tp("shared.count.vouchers", items.length));
  lines.push(t('shared.error.notice'));
  lines.push(t('shared.form.help', { amount: fmtRp(total) }));
  lines.push("pakai t('shared.banner.cta') untuk teks");
  lines.push(t('shared.banner.hint', { amount: fmtRp(total) }));
  return lines;
}

