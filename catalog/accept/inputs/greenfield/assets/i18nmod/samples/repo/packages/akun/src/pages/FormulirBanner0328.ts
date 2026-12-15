// akun/pages/FormulirBanner0328.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirBanner0328(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.empty.hint', { amount: fmtRp(total) }));
  lines.push(t("akun.summary.cta"));
  lines.push(t('akun.detail.title'));
  lines.push(tp("akun.count.reviews", items.length));
  lines.push(
    tp(
      'akun.count.stores',
      items.length,
    ),
  );
  return lines;
}

